<%@ page contentType="text/html;charset=UTF-8" language="java" %>
<%@ page import="com.medibook.config.Config" %>
<!DOCTYPE html>
<html>
<head>
    <title><%= Config.CLINIC_NAME %> - Login</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 420px; margin: 40px auto; padding: 20px; }
        input, button { width: 100%; padding: 10px; margin: 8px 0; box-sizing: border-box; }
        button { background: #0066cc; color: white; border: none; cursor: pointer; }
        .msg { color: green; }
    </style>
</head>
<body>
    <h2><%= Config.CLINIC_NAME %> - Login</h2>
    <% if ("1".equals(request.getParameter("registered"))) { %>
        <p class="msg">Registration successful! Please log in.</p>
    <% } %>
    <form action="login" method="post">
        <label>Email</label>
        <input type="email" name="email" required>

        <label>Password</label>
        <input type="password" name="password" required>

        <button type="submit">Login</button>
    </form>
    <p>New patient? <a href="register.jsp">Create an account</a></p>
</body>
</html>