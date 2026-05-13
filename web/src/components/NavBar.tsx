import { Link, useNavigate } from "react-router-dom";
import { clearToken, isLoggedIn } from "../auth";

export default function NavBar() {
  const nav = useNavigate();
  const logged = isLoggedIn();
  return (
    <nav className="bg-white border-b">
      <div className="max-w-6xl mx-auto p-4 flex gap-4">
        <Link to="/listings" className="font-bold">DOM.RIA Aggregator</Link>
        <Link to="/listings">Оголошення</Link>
        {logged && <Link to="/saved-searches">Збережені пошуки</Link>}
        {logged && <Link to="/my/FAVORITE">Обране</Link>}
        {logged && <Link to="/my/VIEWED">Переглянуті</Link>}
        {logged && <Link to="/my/NOT_INTERESTED">Нецікаві</Link>}
        <div className="ml-auto" />
        {logged ? (
          <button onClick={() => { clearToken(); nav("/listings"); }}>Вийти</button>
        ) : (
          <>
            <Link to="/login">Увійти</Link>
            <Link to="/register">Реєстрація</Link>
          </>
        )}
      </div>
    </nav>
  );
}
