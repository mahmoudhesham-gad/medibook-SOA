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

@WebServlet("/quote")
public class QuoteServlet extends HttpServlet {

    private final HttpClient httpClient = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(3))
            .build();
    private final Gson gson = new Gson();

    @Override
    protected void doGet(HttpServletRequest request, HttpServletResponse response)
            throws ServletException, IOException {

        HttpSession session = request.getSession(false);
        if (session == null || session.getAttribute("patient_id") == null) {
            response.sendRedirect("login.jsp");
            return;
        }

        int patientId = Integer.parseInt(session.getAttribute("patient_id").toString());
        String doctorIdParam = request.getParameter("doctor_id");
        String slotIdParam = request.getParameter("slot_id");

        if (doctorIdParam == null || slotIdParam == null) {
            forwardError(request, response, "Missing doctor or slot selection.");
            return;
        }

        try {
            int doctorId = Integer.parseInt(doctorIdParam);
            int slotId = Integer.parseInt(slotIdParam);

            // Replace Config.DOCTOR_URL / Config.BILLING_URL with your exact constant names in Config.java if different
            String doctorBaseUrl = Config.DOCTOR_URL;
            String billingBaseUrl = Config.BILLING_URL;

            // 1. Fetch Doctor
            HttpRequest docReq = HttpRequest.newBuilder()
                    .uri(URI.create(doctorBaseUrl + "/api/doctors/" + doctorId))
                    .timeout(Duration.ofSeconds(3))
                    .GET()
                    .build();
            HttpResponse<String> docRes = httpClient.send(docReq, HttpResponse.BodyHandlers.ofString());
            if (docRes.statusCode() >= 400) {
                forwardApiError(request, response, docRes.body());
                return;
            }
            JsonObject doctorJson = JsonParser.parseString(docRes.body()).getAsJsonObject();

            // 2. Fetch Slot
            HttpRequest slotReq = HttpRequest.newBuilder()
                    .uri(URI.create(doctorBaseUrl + "/api/slots/" + slotId))
                    .timeout(Duration.ofSeconds(3))
                    .GET()
                    .build();
            HttpResponse<String> slotRes = httpClient.send(slotReq, HttpResponse.BodyHandlers.ofString());
            if (slotRes.statusCode() >= 400) {
                forwardApiError(request, response, slotRes.body());
                return;
            }
            JsonObject slotJson = JsonParser.parseString(slotRes.body()).getAsJsonObject();

            // 3. Call Billing Service POST /api/billing/quote
            JsonObject payload = new JsonObject();
            payload.addProperty("patient_id", patientId);
            payload.addProperty("doctor_id", doctorId);

            HttpRequest quoteReq = HttpRequest.newBuilder()
                    .uri(URI.create(billingBaseUrl + "/api/billing/quote"))
                    .timeout(Duration.ofSeconds(3))
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(gson.toJson(payload)))
                    .build();
            HttpResponse<String> quoteRes = httpClient.send(quoteReq, HttpResponse.BodyHandlers.ofString());
            if (quoteRes.statusCode() >= 400) {
                forwardApiError(request, response, quoteRes.body());
                return;
            }
            JsonObject quoteJson = JsonParser.parseString(quoteRes.body()).getAsJsonObject();

            request.setAttribute("doctor", doctorJson);
            request.setAttribute("slot", slotJson);
            request.setAttribute("quote", quoteJson);

            request.getRequestDispatcher("book.jsp").forward(request, response);

        } catch (IOException | InterruptedException e) {
            forwardError(request, response, "This service is temporarily unavailable, please try again");
        } catch (NumberFormatException e) {
            forwardError(request, response, "Invalid doctor or slot ID.");
        }
    }

    private void forwardApiError(HttpServletRequest request, HttpServletResponse response, String body)
            throws ServletException, IOException {
        try {
            JsonObject errObj = JsonParser.parseString(body).getAsJsonObject().getAsJsonObject("error");
            forwardError(request, response, errObj.get("message").getAsString());
        } catch (Exception e) {
            forwardError(request, response, "Could not load booking quote.");
        }
    }

    private void forwardError(HttpServletRequest request, HttpServletResponse response, String message)
            throws ServletException, IOException {
        request.setAttribute("error", message);
        request.setAttribute("errorMessage", message);
        request.getRequestDispatcher("error.jsp").forward(request, response);
    }
}