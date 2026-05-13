import { useParams, Link } from "react-router-dom";
import { useQuery } from "@apollo/client";
import { LISTING } from "../gql/listings";
import CommentList from "../components/CommentList";
import TagChips from "../components/TagChips";
import RatingStars from "../components/RatingStars";
import CategoryToggle from "../components/CategoryToggle";
import { isLoggedIn } from "../auth";

export default function ListingDetailPage() {
  const { id } = useParams();
  const { data, loading, error, refetch } = useQuery(LISTING, { variables: { id }, fetchPolicy: "cache-and-network" });
  const refresh = () => { refetch(); };
  if (loading) return <div>Завантаження…</div>;
  if (error) return <div className="text-red-600">{error.message}</div>;
  if (!data?.listing) return <div>Не знайдено</div>;
  const l = data.listing;
  const price = l.priceUsd ?? l.priceUah;
  const logged = isLoggedIn();

  return (
    <article className="bg-white p-6 rounded shadow space-y-4">
      <Link to="/listings" className="text-blue-600">← До списку</Link>
      <h1 className="text-2xl font-bold">{l.title}</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
        {l.photoUrls.map((u: string, i: number) => (
          <img key={i} src={u} alt="" className="w-full h-32 object-cover rounded" />
        ))}
      </div>
      {price !== null && <div className="text-2xl text-green-700 font-bold">{price.toLocaleString()} {l.currency === "USD" ? "$" : "грн"}</div>}
      <div className="text-gray-700">{l.rooms ? `${l.rooms} кімн. · ` : ""}{l.areaTotal ? `${l.areaTotal} м² · ` : ""}{l.floor ? `${l.floor}/${l.floorsTotal} пов.` : ""}</div>
      <div className="text-gray-600">{l.city}{l.district ? `, ${l.district}` : ""}{l.address ? `, ${l.address}` : ""}</div>
      {l.description && <p className="whitespace-pre-line">{l.description}</p>}
      <a href={l.sourceUrl} target="_blank" rel="noreferrer" className="inline-block text-blue-600">Перейти на DOM.RIA →</a>

      {logged ? (
        <section className="space-y-4 pt-4 border-t">
          <div>
            <h2 className="font-semibold">Категорія</h2>
            <CategoryToggle listingId={l.id} current={l.myCategory} refetch={refresh} />
          </div>
          <div>
            <h2 className="font-semibold">Оцінка</h2>
            <RatingStars listingId={l.id} value={l.myRating} refetch={refresh} />
          </div>
          <div>
            <h2 className="font-semibold">Теги</h2>
            <TagChips listingId={l.id} myTags={l.myTags} refetch={refresh} />
          </div>
          <div>
            <h2 className="font-semibold">Замітки</h2>
            <CommentList listingId={l.id} comments={l.myComments} refetch={refresh} />
          </div>
        </section>
      ) : (
        <p className="text-sm text-gray-600">Увійдіть, щоб залишати замітки, теги, оцінки.</p>
      )}
    </article>
  );
}
