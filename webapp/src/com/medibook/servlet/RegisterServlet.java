package com.medibook.servlet;

import com.google.gson.JsonObject;
import com.medibook.config.Config;
import com.medibook.util.ApiClient;
import jakarta.servlet.ServletException;
import jakarta.servlet.annotation.WebServlet;
import jakarta.servlet.http.HttpServlet;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;

@WebServlet("/register")
public class RegisterServlet extends HttpServlet {
    @Override
    protected void doPost(HttpServletRequest req, HttpServletResponse resp) throws ServletException, IOException {
        JsonObject payload = new JsonObject();
        payload.addProperty("name", req.getParameter("name"));
        payload.addProperty("email", req.getParameter("email"));
        payload.addProperty("phone", req.getParameter("phone"));
        payload.addProperty("password", req.getParameter("password"));

        String plan = req.getParameter("insurance_plan_code");
        if (plan != null && !plan.isEmpty() && !plan.equals("NONE")) {
            payload.addProperty("insurance_plan_code", plan);
        }

        ApiClient.ApiResponse apiRes = ApiClient.post(Config.PATIENT_SERVICE_URL + "/api/patients/register", payload);

        if (apiRes.isSuccess()) {
            resp.sendRedirect("login.jsp?registered=1");
        } else {
            req.setAttribute("errorMessage", apiRes.errorMessage);
            req.getRequestDispatcher("error.jsp").forward(req, resp);
        }
    }
}