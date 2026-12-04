import { createContext, useContext } from 'react';

export const ReferenceContext = createContext(null);

export function useReference() {
  return useContext(ReferenceContext);
}
