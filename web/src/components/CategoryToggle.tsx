import { useMutation } from "@apollo/client";
import { SET_CATEGORY, CLEAR_CATEGORY } from "../gql/categories";

const NAMES = ["FAVORITE", "VIEWED", "NOT_INTERESTED"] as const;
const LABEL: Record<string, string> = {
  FAVORITE: "Обране", VIEWED: "Переглянуто", NOT_INTERESTED: "Не цікаво",
};

type Props = { listingId: string; current: string | null; refetch: () => void };

export default function CategoryToggle({ listingId, current, refetch }: Props) {
  const [set] = useMutation(SET_CATEGORY, { onCompleted: refetch });
  const [clr] = useMutation(CLEAR_CATEGORY, { onCompleted: refetch });
  return (
    <div className="flex gap-2">
      {NAMES.map(n => (
        <button key={n}
          className={`px-3 py-1 rounded border ${current === n ? "bg-blue-600 text-white" : "bg-white"}`}
          onClick={() => current === n ? clr({ variables: { listingId } }) : set({ variables: { listingId, category: n } })}>
          {LABEL[n]}
        </button>
      ))}
    </div>
  );
}
