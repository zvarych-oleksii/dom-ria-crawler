import { useState } from "react";
import { useMutation } from "@apollo/client";
import { useNavigate, Link } from "react-router-dom";
import { LOGIN } from "../gql/auth";
import { setToken } from "../auth";

export default function Login() {
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [run, { loading, error }] = useMutation(LOGIN);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const r = await run({ variables: { email, password } });
    if (r.data?.login?.token) {
      setToken(r.data.login.token);
      nav("/listings");
    }
  };

  return (
    <form onSubmit={onSubmit} className="max-w-sm mx-auto bg-white p-6 rounded shadow space-y-3">
      <h1 className="text-2xl font-bold">Вхід</h1>
      <input className="w-full border p-2 rounded" type="email" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} required />
      <input className="w-full border p-2 rounded" type="password" placeholder="Пароль" value={password} onChange={e=>setPassword(e.target.value)} required />
      <button disabled={loading} className="w-full bg-blue-600 text-white py-2 rounded">{loading ? "..." : "Увійти"}</button>
      {error && <p className="text-red-600 text-sm">{error.message}</p>}
      <p className="text-sm">Немає акаунту? <Link className="text-blue-600" to="/register">Реєстрація</Link></p>
    </form>
  );
}
