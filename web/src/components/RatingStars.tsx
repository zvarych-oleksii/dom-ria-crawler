import { useMutation } from "@apollo/client";
import { SET_RATING, CLEAR_RATING } from "../gql/ratings";

type Props = { listingId: string; value: number | null; refetch: () => void };

export default function RatingStars({ listingId, value, refetch }: Props) {
  const [set] = useMutation(SET_RATING, { onCompleted: refetch });
  const [clr] = useMutation(CLEAR_RATING, { onCompleted: refetch });
  return (
    <div className="flex gap-1">
      {[1, 2, 3, 4, 5].map(n => (
        <button key={n} onClick={() => set({ variables: { listingId, score: n } })} className="text-2xl">
          {value != null && n <= value ? "★" : "☆"}
        </button>
      ))}
      {value != null && <button onClick={() => clr({ variables: { listingId } })} className="ml-2 text-sm">очистити</button>}
    </div>
  );
}
