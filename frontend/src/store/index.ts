import { create } from 'zustand';

type AppState = {
  language: 'ta' | 'en';
  setLanguage: (lang: 'ta' | 'en') => void;
  stage: 'portal' | 'cosmic';
  setStage: (stage: 'portal' | 'cosmic') => void;
};

export const useStore = create<AppState>((set) => ({
  language: 'ta',
  setLanguage: (lang) => set({ language: lang }),
  stage: 'portal',
  setStage: (stage) => set({ stage })
}));
