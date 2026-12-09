import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
<<<<<<< HEAD
import App from "./App";
import { AuthProvider } from "./context/AuthContext";
=======
import App from "./App.jsx";
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
import "./index.css";

ReactDOM.createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <BrowserRouter>
<<<<<<< HEAD
      <AuthProvider>
        <App />
      </AuthProvider>
=======
      <App />
>>>>>>> d937215b7c3a928e47dd133288b053383aabd62b
    </BrowserRouter>
  </React.StrictMode>
);
