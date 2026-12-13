package com.medibook.servlet;

import com.google.gson.Gson;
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

@WebServlet("/book")
public class BookServlet extends HttpServlet {

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();
    private final Gson gson = new Gson();

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp");
            return;
        }

        int patientId = Integer.parseInt(session.getAttribute("patient_id").toString());
        String doctorIdParam = request.getParameter("doctor_id");
        String slotIdParam = request.getParameter("slot_id");
        String reason = request.getParameter("reason");
        if (reason == null || reason.trim().isEmpty()) {
            reason = "General Consultation";
        }

        try {
            int doctorId = Integer.parseInt(doctorIdParam);
            int slotId = Integer.parseInt(slotIdParam);

            // Replace Config.APPOINTMENT_URL with your exact constant name in Config.java if different
            String appointmentBaseUrl = Config.APPOINTMENT_URL;

            JsonObject payload = new JsonObject();
            payload.addProperty("patient_id", patientId);
            payload.addProperty("doctor_id", doctorId);
            payload.addProperty("slot_id", slotId);
            payload.addProperty("reason", reason.trim());

            HttpRequest bookReq = HttpRequest.newBuilder()
                    .uri(URI.create(appointmentBaseUrl + "/api/appointments/book"))
                    .timeout(Duration.ofSeconds(5))
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(gson.toJson(payload)))
                    .build();

            HttpResponse<String> bookRes = httpClient.send(bookReq, HttpResponse.BodyHandlers.ofString());

            if (bookRes.statusCode() != 201) {
                forwardApiError(request, response, bookRes.body());
                return;
            }

            JsonObject bookingJson = JsonParser.parseString(bookRes.body()).getAsJsonObject();
            request.setAttribute("booking", bookingJson);

            request.getRequestDispatcher("confirmation.jsp").forward(request, response);

        } catch (IOException | InterruptedException e) {
            forwardError(request, response, "This service is temporarily unavailable, please try again");
        } catch (NumberFormatException e) {
            forwardError(request, response, "Invalid booking parameters.");
        }
    }

    private void forwardApiError(HttpServletRequest request, HttpServletResponse response, String body)
            throws ServletException, IOException {
        try {
            JsonObject errObj = JsonParser.parseString(body).getAsJsonObject().getAsJsonObject("error");
            forwardError(request, response, errObj.get("message").getAsString());
        } catch (Exception e) {
            forwardError(request, response, "Could not complete your booking.");
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("error", message);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("error.jsp").forward(request, response);
    }
}