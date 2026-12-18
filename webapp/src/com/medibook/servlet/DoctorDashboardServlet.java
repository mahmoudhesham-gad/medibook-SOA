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

@WebServlet("/doctor-dashboard")
public class DoctorDashboardServlet extends HttpServlet {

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

        String doctorIdParam = request.getParameter("doctor_id");
        String dateParam = request.getParameter("date");

        try {
            // 1. Always fetch all doctors for the dropdown selector
            HttpRequest docReq = HttpRequest.newBuilder()
                    .uri(URI.create(Config.DOCTOR_SERVICE_URL + "/api/doctors"))
                    .timeout(Duration.ofSeconds(3))
                    .GET()
                    .build();

            HttpResponse<String> docRes = httpClient.send(docReq, HttpResponse.BodyHandlers.ofString());
            if (docRes.statusCode() >= 400) {
                forwardApiError(request, response, docRes.body());
                return;
            }
            JsonArray doctors = JsonParser.parseString(docRes.body()).getAsJsonArray();
            request.setAttribute("doctors", doctors);

            // 2. If doctor_id and date are provided, fetch that day's appointments
            if (doctorIdParam != null && !doctorIdParam.isEmpty()
                    && dateParam != null && !dateParam.isEmpty()) {
                int doctorId = Integer.parseInt(doctorIdParam);
                String apptUrl = Config.APPOINTMENT_SERVICE_URL + "/api/appointments?doctor_id=" + doctorId + "&date=" + dateParam;

                HttpRequest apptReq = HttpRequest.newBuilder()
                        .uri(URI.create(apptUrl))
                        .timeout(Duration.ofSeconds(5))
                        .GET()
                        .build();

                HttpResponse<String> apptRes = httpClient.send(apptReq, HttpResponse.BodyHandlers.ofString());
                if (apptRes.statusCode() >= 400) {
                    forwardApiError(request, response, apptRes.body());
                    return;
                }

                JsonArray appointments = JsonParser.parseString(apptRes.body()).getAsJsonArray();
                for (int i = 0; i < appointments.size(); i++) {
                    JsonObject appt = appointments.get(i).getAsJsonObject();
                    if (!appt.has("patient_name") && appt.has("patient_id")) {
                        try {
                            int pId = appt.get("patient_id").getAsInt();
                            HttpRequest pReq = HttpRequest.newBuilder()
                                    .uri(URI.create(Config.PATIENT_SERVICE_URL + "/api/patients/" + pId))
                                    .timeout(Duration.ofSeconds(3))
                                    .GET()
                                    .build();
                            HttpResponse<String> pRes = httpClient.send(pReq, HttpResponse.BodyHandlers.ofString());
                            if (pRes.statusCode() == 200) {
                                JsonObject pObj = JsonParser.parseString(pRes.body()).getAsJsonObject();
                                if (pObj.has("name")) {
                                    appt.addProperty("patient_name", pObj.get("name").getAsString());
                                }
                            }
                        } catch (Exception ignored) {}
                    }
                    if (!appt.has("start_time") && appt.has("slot_id")) {
                        try {
                            int sId = appt.get("slot_id").getAsInt();
                            HttpRequest sReq = HttpRequest.newBuilder()
                                    .uri(URI.create(Config.DOCTOR_SERVICE_URL + "/api/slots/" + sId))
                                    .timeout(Duration.ofSeconds(3))
                                    .GET()
                                    .build();
                            HttpResponse<String> sRes = httpClient.send(sReq, HttpResponse.BodyHandlers.ofString());
                            if (sRes.statusCode() == 200) {
                                JsonObject sObj = JsonParser.parseString(sRes.body()).getAsJsonObject();
                                if (sObj.has("start_time")) {
                                    appt.addProperty("start_time", sObj.get("start_time").getAsString());
                                }
                            }
                        } catch (Exception ignored) {}
                    }
                }
                request.setAttribute("appointments", appointments);
                request.setAttribute("selectedDoctorId", doctorId);
                request.setAttribute("selectedDate", dateParam);
            }

            request.getRequestDispatcher("doctor.jsp").forward(request, response);

        } catch (IOException | InterruptedException e) {
            forwardError(request, response, "This service is temporarily unavailable, please try again");
        } catch (NumberFormatException e) {
            forwardError(request, response, "Invalid doctor ID.");
        }
    }

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp");
            return;
        }

        String appointmentIdParam = request.getParameter("appointment_id");
        String doctorId = request.getParameter("doctor_id");
        String date = request.getParameter("date");

        if (appointmentIdParam == null) {
            forwardError(request, response, "Missing appointment ID.");
            return;
        }

        try {
            int appointmentId = Integer.parseInt(appointmentIdParam);
            String completeUrl = Config.APPOINTMENT_SERVICE_URL + "/api/appointments/" + appointmentId + "/complete";

            HttpRequest req = HttpRequest.newBuilder()
                    .uri(URI.create(completeUrl))
                    .timeout(Duration.ofSeconds(5))
                    .PUT(HttpRequest.BodyPublishers.noBody())
                    .build();

            HttpResponse<String> res = httpClient.send(req, HttpResponse.BodyHandlers.ofString());
            if (res.statusCode() >= 400) {
                forwardApiError(request, response, res.body());
                return;
            }

            String redirect = "doctor-dashboard?msg=completed";
            if (doctorId != null && !doctorId.isEmpty()) {
                redirect += "&doctor_id=" + doctorId;
            }
            if (date != null && !date.isEmpty()) {
                redirect += "&date=" + date;
            }
            response.sendRedirect(redirect);

        } catch (IOException | InterruptedException e) {
            forwardError(request, response, "This service is temporarily unavailable, please try again");
        } catch (NumberFormatException e) {
            forwardError(request, response, "Invalid appointment ID.");
        }
    }

    private void forwardApiError(HttpServletRequest request, HttpServletResponse response, String body)
            throws ServletException, IOException {
        try {
            JsonObject errObj = JsonParser.parseString(body).getAsJsonObject().getAsJsonObject("error");
            forwardError(request, response, errObj.get("message").getAsString());
        } catch (Exception e) {
            forwardError(request, response, "Could not complete the requested operation.");
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("error", message);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("error.jsp").forward(request, response);
    }
}