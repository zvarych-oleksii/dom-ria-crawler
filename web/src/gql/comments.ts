import { gql } from "@apollo/client";

export const ADD_COMMENT = gql`
  mutation AddComment($listingId: ID!, $body: String!) {
    addComment(listingId: $listingId, body: $body) { id body createdAt updatedAt }
  }
`;
export const UPDATE_COMMENT = gql`
  mutation UpdateComment($id: ID!, $body: String!) {
    updateComment(id: $id, body: $body) { id body updatedAt }
  }
`;
export const DELETE_COMMENT = gql`
  mutation DeleteComment($id: ID!) { deleteComment(id: $id) }
`;
