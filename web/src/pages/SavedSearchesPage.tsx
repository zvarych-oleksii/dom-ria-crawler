import { useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { MY_SAVED, CREATE_SAVED, DELETE_SAVED, RUN_SAVED } from "../gql/savedSearches";

export default function SavedSearchesPage() {
  const { data, refetch } = useQuery(MY_SAVED, { fetchPolicy: "cache-and-network" });
  const [name, setName] = useState("");
  const [city, setCity] = useState("Київ");
  const [create] = useMutation(CREATE_SAVED, { onCompleted: () => refetch() });
  const [del] = useMutation(DELETE_SAVED, { onCompleted: () => refetch() });
  const [run] = useMutation(RUN_SAVED, { onCompleted: () => refetch() });

  return (
    <div className="space-y-4">
      <form className="bg-white p-4 rounded shadow flex gap-2 items-end"
            onSubmit={e => { e.preventDefault(); create({ variables: { name, filters: { city } } }); setName(""); }}>
        <label className="flex-1">
          <span className="text-sm">Назва</span>
          <input className="w-full border p-2 rounded" value={name} onChange={e => setName(e.target.value)} required />
        </label>
        <label className="flex-1">
          <span className="text-sm">Місто</span>
          <input className="w-full border p-2 rounded" value={city} onChange={e => setCity(e.target.value)} />
        </label>
        <button className="px-4 py-2 bg-blue-600 text-white rounded">Створити</button>
      </form>

      <ul className="space-y-2">
        {data?.mySavedSearches?.map((s: any) => (
          <li key={s.id} className="bg-white p-4 rounded shadow flex items-center gap-3">
            <div className="flex-1">
              <div className="font-semibold">{s.name}</div>
              <div className="text-sm text-gray-600">{JSON.stringify(s.filters)}</div>
              {s.lastRunAt && <div className="text-xs text-gray-500">Останній запуск: {new Date(s.lastRunAt).toLocaleString()}</div>}
            </div>
            <button className="px-3 py-1 bg-green-600 text-white rounded" onClick={() => run({ variables: { id: s.id } })}>Запустити зараз</button>
            <button className="px-3 py-1 bg-red-600 text-white rounded" onClick={() => del({ variables: { id: s.id } })}>Видалити</button>
          </li>
        ))}
      </ul>
    </div>
  );
}
