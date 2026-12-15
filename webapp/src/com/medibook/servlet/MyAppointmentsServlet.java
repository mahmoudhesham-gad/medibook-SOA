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
            // Replace Config.PATIENT_URL with your exact constant name in Config.java if different
            String url = Config.PATIENT_URL + "/api/patients/" + patientId + "/appointments";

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

            request.setAttribute("profile", data);
            request.setAttribute("appointments", appointments);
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