import React, { createContext, useContext } from 'react';
export type AccentCtx = { accent: string; neighbor: string };
export const AccentContext = createContext<AccentCtx>({ accent: '#2F7BFF', neighbor: '#8B5CF6' });
export const useAccent = () => useContext(AccentContext);
