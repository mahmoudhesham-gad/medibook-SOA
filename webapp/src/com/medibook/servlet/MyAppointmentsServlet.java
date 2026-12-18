package com.medibook.servlet;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.medibook.config.Config;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.HashMap;
import java.util.Map;

@WebServlet("/my-appointments")
public class MyAppointmentsServlet extends HttpServlet {

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp");
            return;
        }

        int patientId = Integer.parseInt(session.getAttribute("patient_id").toString());

        try {
            String url = Config.PATIENT_SERVICE_URL + "/api/patients/" + patientId + "/appointments";

            HttpRequest req = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .timeout(Duration.ofSeconds(4))
                    .GET()
                    .build();

            HttpResponse<String> res = httpClient.send(req, HttpResponse.BodyHandlers.ofString());

            if (res.statusCode() >= 400) {
                forwardApiError(request, response, res.body());
                return;
            }

            JsonObject data = JsonParser.parseString(res.body()).getAsJsonObject();
            JsonArray appointments = data.has("appointments") && data.get("appointments").isJsonArray()
                    ? data.getAsJsonArray("appointments")
                    : new JsonArray();

            Map<Integer, JsonArray> availableSlotsByDoctor = new HashMap<>();
            for (int i = 0; i < appointments.size(); i++) {
                JsonObject appt = appointments.get(i).getAsJsonObject();
                int docId = appt.get("doctor_id").getAsInt();
                int slotId = appt.get("slot_id").getAsInt();
                int apptId = appt.get("appointment_id").getAsInt();

                // Enrich doctor name
                try {
                    HttpRequest dReq = HttpRequest.newBuilder()
                            .uri(URI.create(Config.DOCTOR_SERVICE_URL + "/api/doctors/" + docId))
                            .timeout(Duration.ofSeconds(3))
                            .GET()
                            .build();
                    HttpResponse<String> dRes = httpClient.send(dReq, HttpResponse.BodyHandlers.ofString());
                    if (dRes.statusCode() == 200) {
                        JsonObject dObj = JsonParser.parseString(dRes.body()).getAsJsonObject();
                        if (dObj.has("name")) appt.addProperty("doctor_name", dObj.get("name").getAsString());
                    }
                } catch (Exception ignored) {}

                // Enrich slot date & time
                try {
                    HttpRequest sReq = HttpRequest.newBuilder()
                            .uri(URI.create(Config.DOCTOR_SERVICE_URL + "/api/slots/" + slotId))
                            .timeout(Duration.ofSeconds(3))
                            .GET()
                            .build();
                    HttpResponse<String> sRes = httpClient.send(sReq, HttpResponse.BodyHandlers.ofString());
                    if (sRes.statusCode() == 200) {
                        JsonObject sObj = JsonParser.parseString(sRes.body()).getAsJsonObject();
                        if (sObj.has("slot_date")) appt.addProperty("slot_date", sObj.get("slot_date").getAsString());
                        if (sObj.has("start_time")) appt.addProperty("start_time", sObj.get("start_time").getAsString());
                    }
                } catch (Exception ignored) {}

                // Enrich invoice total
                try {
                    HttpRequest invReq = HttpRequest.newBuilder()
                            .uri(URI.create(Config.BILLING_SERVICE_URL + "/api/billing/invoices/" + apptId))
                            .timeout(Duration.ofSeconds(3))
                            .GET()
                            .build();
                    HttpResponse<String> invRes = httpClient.send(invReq, HttpResponse.BodyHandlers.ofString());
                    if (invRes.statusCode() == 200) {
                        JsonObject invObj = JsonParser.parseString(invRes.body()).getAsJsonObject();
                        if (invObj.has("total")) appt.addProperty("total", invObj.get("total").getAsDouble());
                    }
                } catch (Exception ignored) {}

                // For CONFIRMED appointments, fetch available slots for the same doctor (F2 Reschedule)
                if ("CONFIRMED".equalsIgnoreCase(appt.get("status").getAsString())
                        && !availableSlotsByDoctor.containsKey(docId)) {
                    try {
                        HttpRequest slotsReq = HttpRequest.newBuilder()
                                .uri(URI.create(Config.DOCTOR_SERVICE_URL + "/api/doctors/" + docId + "/slots"))
                                .timeout(Duration.ofSeconds(3))
                                .GET()
                                .build();
                        HttpResponse<String> slotsRes = httpClient.send(slotsReq, HttpResponse.BodyHandlers.ofString());
                        if (slotsRes.statusCode() == 200) {
                            availableSlotsByDoctor.put(docId, JsonParser.parseString(slotsRes.body()).getAsJsonArray());
                        }
                    } catch (Exception ignored) {}
                }
            }

            request.setAttribute("profile", data);
            request.setAttribute("appointments", appointments);
            request.setAttribute("availableSlotsByDoctor", availableSlotsByDoctor);
            request.getRequestDispatcher("my-appointments.jsp").forward(request, response);

        } catch (IOException | InterruptedException e) {
            forwardError(request, response, "This service is temporarily unavailable, please try again");
        }
    }

    private void forwardApiError(HttpServletRequest request, HttpServletResponse response, String body)
            throws ServletException, IOException {
        try {
            JsonObject errObj = JsonParser.parseString(body).getAsJsonObject().getAsJsonObject("error");
            forwardError(request, response, errObj.get("message").getAsString());
        } catch (Exception e) {
            forwardError(request, response, "Unable to load your appointments.");
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("error", message);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("error.jsp").forward(request, response);
    }
}