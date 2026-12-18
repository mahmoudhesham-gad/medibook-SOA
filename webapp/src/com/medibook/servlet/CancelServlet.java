package com.medibook.servlet;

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

@WebServlet("/cancel-appointment")
public class CancelServlet extends HttpServlet {

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();

    @Override
    protected void doPost(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp");
            return;
        }

        String appointmentIdParam = request.getParameter("appointment_id");
        if (appointmentIdParam == null) {
            forwardError(request, response, "Missing appointment ID.");
            return;
        }

        try {
            int appointmentId = Integer.parseInt(appointmentIdParam);
            String url = Config.APPOINTMENT_SERVICE_URL + "/api/appointments/" + appointmentId + "/cancel";

            HttpRequest req = HttpRequest.newBuilder()
                    .uri(URI.create(url))
                    .timeout(Duration.ofSeconds(5))
                    .PUT(HttpRequest.BodyPublishers.noBody())
                    .build();

            HttpResponse<String> res = httpClient.send(req, HttpResponse.BodyHandlers.ofString());

            if (res.statusCode() >= 400) {
                forwardApiError(request, response, res.body());
                return;
            }

            response.sendRedirect("my-appointments?msg=cancelled");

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
            forwardError(request, response, "Could not cancel the appointment.");
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("error", message);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("error.jsp").forward(request, response);
    }
}
