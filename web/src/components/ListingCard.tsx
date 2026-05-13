import { Link } from "react-router-dom";

type Props = {
  listing: {
    id: string; title: string;
    priceUsd: number | null; priceUah: number | null; currency: string;
    rooms: number | null; areaTotal: number | null; floor: number | null; floorsTotal: number | null;
    city: string; district: string | null;
    photoUrls: string[];
  };
};

export default function ListingCard({ listing }: Props) {
  const price = listing.priceUsd ?? listing.priceUah;
  return (
    <Link to={`/listings/${listing.id}`} className="block bg-white rounded shadow hover:shadow-md overflow-hidden">
      {listing.photoUrls[0] && (
        <img src={listing.photoUrls[0]} alt="" className="w-full h-48 object-cover" />
      )}
      <div className="p-4">
        <div className="font-semibold text-lg line-clamp-2">{listing.title}</div>
        {price !== null && (
          <div className="text-xl text-green-700 font-bold mt-1">
            {price.toLocaleString()} {listing.currency === "USD" ? "$" : "грн"}
          </div>
        )}
        <div className="text-sm text-gray-600 mt-2">
          {listing.rooms ? `${listing.rooms} кімн.` : ""}
          {listing.areaTotal ? ` · ${listing.areaTotal} м²` : ""}
          {listing.floor && listing.floorsTotal ? ` · ${listing.floor}/${listing.floorsTotal} пов.` : ""}
        </div>
        <div className="text-sm text-gray-500 mt-1">
          {listing.city}{listing.district ? `, ${listing.district}` : ""}
        </div>
      </div>
    </Link>
  );
}
