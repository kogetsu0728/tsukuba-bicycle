const mapElement = document.querySelector("#map");
const mapMessage = document.querySelector("#map-message");
const legendButtons = document.querySelectorAll(".legend-item");

const map = L.map(mapElement).setView([36.083, 140.11], 13);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const cautionClassNames = {
  水たまり: "caution-puddle",
  危険: "caution-danger",
  通行止め: "caution-closed",
};
const markerCautionPriority = ["通行止め", "危険", "水たまり"];

let allPosts = [];
let selectedCaution = "";
let markersLayer = L.layerGroup().addTo(map);

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function markerClassName(post) {
  const markerCaution = markerCautionPriority.find((caution) =>
    post.cautions.includes(caution),
  );
  return cautionClassNames[markerCaution] || "caution-default";
}

function createMarkerIcon(post) {
  return L.divIcon({
    className: `caution-marker ${markerClassName(post)}`,
    html: `
      <span class="caution-marker-pin"></span>
      <span class="caution-marker-dot"></span>
    `,
    iconSize: [42, 54],
    iconAnchor: [21, 54],
    popupAnchor: [0, -54],
  });
}

function filteredPosts() {
  if (!selectedCaution) {
    return allPosts;
  }
  return allPosts.filter((post) => post.cautions.includes(selectedCaution));
}

function renderPosts() {
  const posts = filteredPosts();
  markersLayer.clearLayers();
  mapMessage.textContent = "";

  if (posts.length === 0) {
    mapMessage.textContent = selectedCaution
      ? `${selectedCaution}の投稿はありません。`
      : "投稿はまだありません。";
    return;
  }

  const markers = [];

  posts.forEach((post) => {
    const marker = L.marker([post.latitude, post.longitude], {
      icon: createMarkerIcon(post),
    }).addTo(markersLayer);
    marker.bindPopup(`
      <strong>${escapeHtml(post.cautions.join(", "))}</strong>
      <p>${escapeHtml(post.body)}</p>
      <a href="/posts/${post.id}">詳細を見る</a>
    `);
    markers.push(marker);
  });

  const group = L.featureGroup(markers);
  map.fitBounds(group.getBounds().pad(0.2));
}

function updateLegendButtons() {
  legendButtons.forEach((button) => {
    const isActive = button.dataset.caution === selectedCaution;
    button.classList.toggle("is-active", isActive);
    button.setAttribute("aria-pressed", isActive ? "true" : "false");
  });
}

async function loadPosts() {
  const response = await fetch(mapElement.dataset.postsUrl);
  allPosts = await response.json();
  renderPosts();
}

legendButtons.forEach((button) => {
  button.setAttribute("aria-pressed", "false");
  button.addEventListener("click", () => {
    selectedCaution =
      selectedCaution === button.dataset.caution ? "" : button.dataset.caution;
    updateLegendButtons();
    renderPosts();
  });
});

loadPosts().catch(() => {
  mapMessage.textContent = "投稿を読み込めませんでした。";
});
