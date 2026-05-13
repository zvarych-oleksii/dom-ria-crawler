import { gql } from "@apollo/client";

export const SET_CATEGORY = gql`mutation SetCategory($listingId: ID!, $category: CategoryName!) { setCategory(listingId: $listingId, category: $category) }`;
export const CLEAR_CATEGORY = gql`mutation ClearCategory($listingId: ID!) { clearCategory(listingId: $listingId) }`;
