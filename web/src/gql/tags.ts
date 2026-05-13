import { gql } from "@apollo/client";

export const TAGS = gql`query Tags { tags { id name } }`;
export const CREATE_TAG = gql`mutation CreateTag($name: String!) { createTag(name: $name) { id name } }`;
export const ASSIGN_TAG = gql`mutation AssignTag($listingId: ID!, $tagId: ID!) { assignTag(listingId: $listingId, tagId: $tagId) }`;
export const UNASSIGN_TAG = gql`mutation UnassignTag($listingId: ID!, $tagId: ID!) { unassignTag(listingId: $listingId, tagId: $tagId) }`;
