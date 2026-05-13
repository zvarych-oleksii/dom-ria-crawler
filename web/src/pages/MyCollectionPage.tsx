import { useParams } from "react-router-dom";
import { useQuery } from "@apollo/client";
import { MY_CATEGORIZED } from "../gql/savedSearches";
import ListingCard from "../components/ListingCard";

const TITLE: Record<string, string> = {
  FAVORITE: "Обране", VIEWED: "Переглянуті", NOT_INTERESTED: "Нецікаві",
};

export default function MyCollectionPage() {
  const { category } = useParams<{ category: string }>();
  const { data, loading } = useQuery(MY_CATEGORIZED, { variables: { category }, fetchPolicy: "cache-and-network" });
  if (loading) return <div>Завантаження…</div>;
  return (
    <section>
      <h1 className="text-2xl font-bold mb-4">{TITLE[category!] ?? category}</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {data?.myCategorized?.map((l: any) => <ListingCard key={l.id} listing={l} />)}
      </div>
    </section>
  );
}
