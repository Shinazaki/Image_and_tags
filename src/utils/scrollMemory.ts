const scrollPositions = new Map<string, number>();

export const saveScrollPosition = (locationKey: string, scrollY: number) => {
  scrollPositions.set(locationKey, scrollY);
};

export const getScrollPosition = (locationKey: string): number | undefined =>
  scrollPositions.get(locationKey);

export const clearScrollPositions = () => {
  scrollPositions.clear();
};
