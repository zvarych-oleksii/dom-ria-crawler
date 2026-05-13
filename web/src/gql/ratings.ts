import { gql } from "@apollo/client";

export const SET_RATING = gql`mutation SetRating($listingId: ID!, $score: Int!) { setRating(listingId: $listingId, score: $score) { score } }`;
export const CLEAR_RATING = gql`mutation ClearRating($listingId: ID!) { clearRating(listingId: $listingId) }`;
