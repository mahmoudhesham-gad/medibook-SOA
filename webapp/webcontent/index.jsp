<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config, com.google.gson.*, java.util.Locale" %>
<%
    if (session.getAttribute("patient_id") == null) {
        response.sendRedirect("login.jsp");
        return;
    }
    JsonArray doctors = (JsonArray) request.getAttribute("doctors");
    if (doctors == null) {
        response.sendRedirect("doctors");
        return;
    }
    String selected = (String) request.getAttribute("selectedSpecialty");
    if (selected == null) selected = "";
%>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Doctors</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 800px; margin: 30px auto; padding: 20px; }
        header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #ccc; padding-bottom: 10px; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: left; }
        th { background: #f4f4f4; }
        .btn { padding: 6px 12px; background: #0066cc; color: white; text-decoration: none; border-radius: 4px; }
    </style>
</head>
<body>
    <header>
        <h2><%= Config.CLINIC_NAME %></h2>
        <div>
            Welcome, <strong><%= session.getAttribute("patient_name") %></strong> |
            <a href="my-appointments">My Appointments</a> |
            <a href="doctor-dashboard">Doctor Dashboard</a> |
            <a href="logout">Logout</a>
        </div>
    </header>

    <h3>Available Doctors</h3>
    <form action="doctors" method="get">
        <label>Filter by Specialty:</label>
        <select name="specialty" onchange="this.form.submit()">
            <option value="" <%= selected.equals("") ? "selected" : "" %>>All Specialties</option>
            <option value="Cardiology" <%= selected.equals("Cardiology") ? "selected" : "" %>>Cardiology</option>
            <option value="ENT" <%= selected.equals("ENT") ? "selected" : "" %>>ENT</option>
            <option value="Dermatology" <%= selected.equals("Dermatology") ? "selected" : "" %>>Dermatology</option>
            <option value="Pediatrics" <%= selected.equals("Pediatrics") ? "selected" : "" %>>Pediatrics</option>
            <option value="Dentistry" <%= selected.equals("Dentistry") ? "selected" : "" %>>Dentistry</option>
        </select>
    </form>

    <table>
        <tr>
            <th>Doctor</th>
            <th>Specialty</th>
            <th>Room</th>
            <th>Consultation Fee</th>
            <th>Action</th>
        </tr>
        <% for (JsonElement el : doctors) {
            JsonObject doc = el.getAsJsonObject();
            int id = doc.get("doctor_id").getAsInt();
            double fee = doc.get("consultation_fee").getAsDouble();
        %>
        <tr>
            <td><%= doc.get("name").getAsString() %></td>
            <td><%= doc.get("specialty").getAsString() %></td>
            <td><%= doc.get("room").getAsString() %></td>
            <td><%= String.format(Locale.US, "%.2f EGP", fee) %></td>
            <td><a class="btn" href="slots?doctor_id=<%= id %>">View Slots</a></td>
        </tr>
        <% } %>
    </table>
</body>
</html>