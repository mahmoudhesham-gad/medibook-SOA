<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config" %>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Register</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 420px; margin: 40px auto; padding: 20px; }
        input, select, button { width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }
        button { background: #0066cc; color: white; border: none; cursor: pointer; }
    </style>
</head>
<body>
    <h2><%= Config.CLINIC_NAME %> - Patient Registration</h2>
    <form action="register" method="post">
        <label>Full Name</label>
        <input type="text" name="name" required>

        <label>Email</label>
        <input type="email" name="email" required>

        <label>Phone (11 digits starting with 01)</label>
        <input type="text" name="phone" pattern="01[0-9]{9}" placeholder="01012345678" required>

        <label>Password (min 6 characters)</label>
        <input type="password" name="password" minlength="6" required>

        <label>Insurance Plan</label>
        <select name="insurance_plan_code">
            <option value="NONE">None (No Insurance)</option>
            <option value="BASIC">BASIC - Basic Health</option>
            <option value="GOLD">GOLD - Gold Care</option>
            <option value="STAFF">STAFF - University Staff</option>
        </select>

        <button type="submit">Register</button>
    </form>
    <p>Already have an account? <a href="login.jsp">Login here</a></p>
</body>
</html>