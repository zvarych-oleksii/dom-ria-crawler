import { useState } from "react";
import { useMutation, useQuery } from "@apollo/client";
import { TAGS, CREATE_TAG, ASSIGN_TAG, UNASSIGN_TAG } from "../gql/tags";

type Props = { listingId: string; myTags: { id: string; name: string }[]; refetch: () => void };

export default function TagChips({ listingId, myTags, refetch }: Props) {
  const { data } = useQuery(TAGS);
  const [name, setName] = useState("");
  const [createTag] = useMutation(CREATE_TAG, { refetchQueries: ["Tags"] });
  const [assign] = useMutation(ASSIGN_TAG, { onCompleted: refetch });
  const [unassign] = useMutation(UNASSIGN_TAG, { onCompleted: refetch });
  const my = new Set(myTags.map(t => t.id));

  return (
    <div>
      <div className="flex flex-wrap gap-2 mb-2">
        {data?.tags?.map((t: any) => (
          <button key={t.id}
            className={`px-2 py-1 rounded text-sm border ${my.has(t.id) ? "bg-blue-600 text-white" : "bg-white"}`}
            onClick={() => my.has(t.id)
              ? unassign({ variables: { listingId, tagId: t.id } })
              : assign({ variables: { listingId, tagId: t.id } })}>{t.name}</button>
        ))}
      </div>
      <form className="flex gap-2" onSubmit={async e => {
        e.preventDefault();
        if (!name.trim()) return;
        const r = await createTag({ variables: { name: name.trim() } });
        const id = r.data?.createTag?.id;
        if (id) await assign({ variables: { listingId, tagId: id } });
        setName("");
      }}>
        <input className="flex-1 border p-2 rounded" placeholder="Новий тег…" value={name} onChange={e => setName(e.target.value)} />
        <button className="px-3 py-2 bg-green-600 text-white rounded">+</button>
      </form>
    </div>
  );
}
