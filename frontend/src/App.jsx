import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Doctor from "./pages/Doctor";
import Reception from "./pages/Reception";
import Display from "./pages/Display";
import ProtectedRoute from "./components/ProtectedRoute";
import Patient from "./pages/Patient";
import Navbar from "./components/Navbar";

function App() {
  return (
  <BrowserRouter>
  <Navbar />
  <Routes>
  <Route path="/login" element={<Login />} />
  <Route path="/register" element={<Register />} />
  <Route
    path="/reception"
    element={
      <ProtectedRoute roles={["admin", "reception"]}>
        <Reception />
      </ProtectedRoute>
    }
  />
  <Route
    path="/doctor"
    element={
      <ProtectedRoute roles={["doctor"]}>
        <Doctor />
      </ProtectedRoute>
    }
  />
  <Route
    path="/display"
    element={
      <ProtectedRoute roles={["admin", "reception", "doctor"]}>
        <Display />
      </ProtectedRoute>
    }
  />
  <Route
    path="/patient"
    element={
      <ProtectedRoute roles={["patient"]}>
        <Patient />
      </ProtectedRoute>
    }
  />
  <Route path="*" element={<Navigate to="/login" />} />
</Routes>
    </BrowserRouter>
  );
}

export default App;