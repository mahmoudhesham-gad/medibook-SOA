package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import jakarta.servlet.http.HttpSession;
import java.io.IOException;

@WebServlet("/login")
public class LoginServlet extends HttpServlet {
    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("email", req.getParameter("email"));
        payload.addProperty("password", req.getParameter("password"));

        ApiClient.ApiResponse apiRes = ApiClient.post(Config.PATIENT_SERVICE_URL + "/api/patients/login", payload);

        if (apiRes.isSuccess()) {
            JsonObject data = JsonParser.parseString(apiRes.body).getAsJsonObject();
            int patientId = data.get("patient_id").getAsInt();
            String name = data.has("name") ? data.get("name").getAsString() : "Patient";

            HttpSession session = req.getSession(true);
            session.setAttribute("patient_id", patientId);
            session.setAttribute("patient_name", name);

            resp.sendRedirect("doctors");
        } else {
            req.setAttribute("errorMessage", apiRes.errorMessage);
            req.getRequestDispatcher("error.jsp").forward(req, resp);
        }
    }
}