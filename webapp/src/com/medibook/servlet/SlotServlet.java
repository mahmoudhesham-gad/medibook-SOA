package com.medibook.servlet;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

@WebServlet("/slots")
public class SlotServlet extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        if (req.getSession(false) == null || req.getSession(false).getAttribute("patient_id") == null) {
            resp.sendRedirect("login.jsp");
            return;
        }

        String doctorId = req.getParameter("doctor_id");
        if (doctorId == null || doctorId.isEmpty()) {
            resp.sendRedirect("doctors");
            return;
        }

        // 1. Fetch doctor details
        ApiClient.ApiResponse docRes = ApiClient.get(Config.DOCTOR_SERVICE_URL + "/api/doctors/" + doctorId);
        if (!docRes.isSuccess()) {
            req.setAttribute("errorMessage", docRes.errorMessage);
            req.getRequestDispatcher("error.jsp").forward(req, resp);
            return;
        }

        // 2. Fetch available slots
        ApiClient.ApiResponse slotsRes = ApiClient.get(Config.DOCTOR_SERVICE_URL + "/api/doctors/" + doctorId + "/slots");
        if (!slotsRes.isSuccess()) {
            req.setAttribute("errorMessage", slotsRes.errorMessage);
            req.getRequestDispatcher("error.jsp").forward(req, resp);
            return;
        }

        JsonObject doctor = JsonParser.parseString(docRes.body).getAsJsonObject();
        JsonArray slots = JsonParser.parseString(slotsRes.body).getAsJsonArray();

        req.setAttribute("doctor", doctor);
        req.setAttribute("slots", slots);
        req.getRequestDispatcher("slots.jsp").forward(req, resp);
    }
}