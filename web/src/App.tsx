import { Routes, Route, Navigate } from "react-router-dom";
import NavBar from "./components/NavBar";
import RequireAuth from "./components/RequireAuth";
import Login from "./pages/Login";
import Register from "./pages/Register";
import ListingsPage from "./pages/ListingsPage";
import ListingDetailPage from "./pages/ListingDetailPage";
import SavedSearchesPage from "./pages/SavedSearchesPage";
import MyCollectionPage from "./pages/MyCollectionPage";

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50 text-gray-900">
      <NavBar />
      <main className="max-w-6xl mx-auto p-4">
        <Routes>
          <Route path="/" element={<Navigate to="/listings" replace />} />
          <Route path="/listings" element={<ListingsPage />} />
          <Route path="/listings/:id" element={<ListingDetailPage />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route path="/saved-searches" element={<RequireAuth><SavedSearchesPage /></RequireAuth>} />
          <Route path="/my/:category" element={<RequireAuth><MyCollectionPage /></RequireAuth>} />
        </Routes>
      </main>
    </div>
  );
}
