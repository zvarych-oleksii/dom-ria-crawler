import { useState } from "react";
import { useMutation } from "@apollo/client";
import { ADD_COMMENT, DELETE_COMMENT, UPDATE_COMMENT } from "../gql/comments";

type C = { id: string; body: string; createdAt: string; updatedAt: string };
type Props = { listingId: string; comments: C[]; refetch: () => void };

export default function CommentList({ listingId, comments, refetch }: Props) {
  const [body, setBody] = useState("");
  const [add] = useMutation(ADD_COMMENT, { onCompleted: refetch });
  const [del] = useMutation(DELETE_COMMENT, { onCompleted: refetch });
  const [upd] = useMutation(UPDATE_COMMENT, { onCompleted: refetch });

  return (
    <div className="space-y-3">
      <form onSubmit={e => { e.preventDefault(); if (body.trim()) { add({ variables: { listingId, body } }); setBody(""); } }} className="flex gap-2">
        <input className="flex-1 border p-2 rounded" placeholder="Додати замітку…" value={body} onChange={e => setBody(e.target.value)} />
        <button className="px-3 py-2 bg-blue-600 text-white rounded">Додати</button>
      </form>
      {comments.map(c => (
        <div key={c.id} className="bg-gray-50 p-3 rounded">
          <div>{c.body}</div>
          <div className="text-xs text-gray-500 mt-1 flex gap-3">
            <span>{new Date(c.createdAt).toLocaleString()}</span>
            <button onClick={() => {
              const next = prompt("Редагувати:", c.body);
              if (next && next !== c.body) upd({ variables: { id: c.id, body: next } });
            }}>Редагувати</button>
            <button className="text-red-600" onClick={() => del({ variables: { id: c.id } })}>Видалити</button>
          </div>
        </div>
      ))}
    </div>
  );
}
