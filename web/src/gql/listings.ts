import { gql } from "@apollo/client";

export const LISTINGS = gql`
  query Listings($first: Int, $offset: Int, $filter: ListingFilter, $orderBy: ListingOrderBy) {
    listings(first: $first, offset: $offset, filter: $filter, orderBy: $orderBy) {
      totalCount
      hasNextPage
      nodes {
        id title sourceUrl priceUsd priceUah currency rooms
        areaTotal floor floorsTotal city district address
        photoUrls listingType scrapedAt
      }
    }
  }
`;

export const LISTING = gql`
  query Listing($id: ID!) {
    listing(id: $id) {
      id title sourceUrl priceUsd priceUah currency rooms
      areaTotal areaLiving areaKitchen floor floorsTotal
      city district address description photoUrls
      listingType postedAt scrapedAt
      myComments { id body createdAt updatedAt }
      myTags { id name }
      myRating
      myCategory
    }
  }
`;
