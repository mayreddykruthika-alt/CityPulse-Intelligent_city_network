// Same four classes and shares as the router policy CITY-QOS
export const CLASS_LABELS = {
  emergency: "Critical Emergency",
  institutional: "High-Priority Institutional",
  normal: "Normal Institutional",
  background: "Low-Priority Background",
};

export const CLASS_TREATMENT = {
  emergency: "Priority queue, 30% guaranteed",
  institutional: "25% guaranteed",
  normal: "15% guaranteed",
  background: "Best effort (what is left)",
};
