import { gql } from "@apollo/client";

export const MY_SAVED = gql`
  query MySavedSearches {
    mySavedSearches { id name filters createdAt lastRunAt }
  }
`;
export const CREATE_SAVED = gql`
  mutation CreateSavedSearch($name: String!, $filters: ListingFilter!) {
    createSavedSearch(name: $name, filters: $filters) { id name }
  }
`;
export const DELETE_SAVED = gql`
  mutation DeleteSavedSearch($id: ID!) { deleteSavedSearch(id: $id) }
`;
export const RUN_SAVED = gql`
  mutation RunSavedSearch($id: ID!) { runSavedSearch(id: $id) }
`;
export const MY_CATEGORIZED = gql`
  query MyCategorized($category: CategoryName!) {
    myCategorized(category: $category) {
      id title priceUsd priceUah currency rooms areaTotal city district photoUrls floor floorsTotal
    }
  }
`;
