import { create } from 'zustand';

type AppState = {
  language: 'ta' | 'en';
  setLanguage: (lang: 'ta' | 'en') => void;
  stage: 'portal' | 'cosmic' | 'report';
  setStage: (stage: 'portal' | 'cosmic' | 'report') => void;
  chartData: any | null;
  setChartData: (data: any) => void;
  birthData: any | null;
  setBirthData: (data: any) => void;
  controlMode: 'orbit' | 'gyro' | 'stereo';
  setControlMode: (mode: 'orbit' | 'gyro' | 'stereo') => void;
  selectedPlanet: string | null;
  setSelectedPlanet: (planet: string | null) => void;
  guidedStage: number;
  setGuidedStage: (step: number) => void;
};

export const useStore = create<AppState>((set) => ({
  language: 'ta',
  setLanguage: (lang) => set({ language: lang }),
  stage: 'portal',
  setStage: (stage) => set({ stage }),
  guidedStage: 2,
  setGuidedStage: (step) => set({ guidedStage: step }),
  chartData: null,
  setChartData: (data) => set({ chartData: data }),
  birthData: null,
  setBirthData: (data) => set({ birthData: data }),
  controlMode: 'orbit',
  setControlMode: (mode) => set({ controlMode: mode }),
  selectedPlanet: null,
  setSelectedPlanet: (planet) => set({ selectedPlanet: planet })
}));
