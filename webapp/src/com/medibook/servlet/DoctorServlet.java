package com.medibook.servlet;

import com.google.gson.JsonArray;
import com.google.gson.JsonParser;
import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;

@WebServlet("/doctors")
public class DoctorServlet extends HttpServlet {
    @Override
    protected void doGet(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        if (req.getSession(false) == null || req.getSession(false).getAttribute("patient_id") == null) {
            resp.sendRedirect("login.jsp");
            return;
        }

        String specialty = req.getParameter("specialty");
        String url = Config.DOCTOR_SERVICE_URL + "/api/doctors";
        if (specialty != null && !specialty.trim().isEmpty()) {
            url += "?specialty=" + URLEncoder.encode(specialty.trim(), StandardCharsets.UTF_8);
        }

        ApiClient.ApiResponse apiRes = ApiClient.get(url);
        if (apiRes.isSuccess()) {
            JsonArray doctors = JsonParser.parseString(apiRes.body).getAsJsonArray();
            req.setAttribute("doctors", doctors);
            req.setAttribute("selectedSpecialty", specialty == null ? "" : specialty);
            req.getRequestDispatcher("index.jsp").forward(req, resp);
        } else {
            req.setAttribute("errorMessage", apiRes.errorMessage);
            req.getRequestDispatcher("error.jsp").forward(req, resp);
        }
    }
}