import { useState } from "react";
import { useMutation } from "@apollo/client";
import { useNavigate, Link } from "react-router-dom";
import { REGISTER } from "../gql/auth";
import { setToken } from "../auth";

export default function Register() {
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [run, { loading, error }] = useMutation(REGISTER);

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const r = await run({ variables: { email, password } });
    if (r.data?.register?.token) {
      setToken(r.data.register.token);
      nav("/listings");
    }
  };

  return (
    <form onSubmit={onSubmit} className="max-w-sm mx-auto bg-white p-6 rounded shadow space-y-3">
      <h1 className="text-2xl font-bold">Реєстрація</h1>
      <input className="w-full border p-2 rounded" type="email" placeholder="Email" value={email} onChange={e=>setEmail(e.target.value)} required />
      <input className="w-full border p-2 rounded" type="password" placeholder="Пароль (мін. 6 символів)" value={password} onChange={e=>setPassword(e.target.value)} required minLength={6} />
      <button disabled={loading} className="w-full bg-green-600 text-white py-2 rounded">{loading ? "..." : "Створити акаунт"}</button>
      {error && <p className="text-red-600 text-sm">{error.message}</p>}
      <p className="text-sm">Вже є акаунт? <Link className="text-blue-600" to="/login">Увійти</Link></p>
    </form>
  );
}
