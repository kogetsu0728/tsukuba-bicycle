const mapElement = document.querySelector("#map");
const mapMessage = document.querySelector("#map-message");

const map = L.map(mapElement).setView([36.083, 140.11], 13);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const cautionClassNames = {
  水たまり: "caution-puddle",
  通行止め: "caution-closed",
  工事中: "caution-work",
  段差: "caution-bump",
  滑りやすい: "caution-slippery",
};

function markerClassName(post) {
  const firstCaution = post.cautions[0];
  return cautionClassNames[firstCaution] || "caution-default";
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

async function loadPosts() {
  const response = await fetch(mapElement.dataset.postsUrl);
  const posts = await response.json();

  if (posts.length === 0) {
    mapMessage.textContent = "投稿はまだありません。";
    return;
  }

  const markers = [];

  posts.forEach((post) => {
    const marker = L.marker([post.latitude, post.longitude], {
      icon: createMarkerIcon(post),
    }).addTo(map);
    marker.bindPopup(`
      <strong>${post.cautions.join(", ")}</strong>
      <p>${post.body}</p>
      <a href="/posts/${post.id}">詳細を見る</a>
    `);
    markers.push(marker);
  });

  const group = L.featureGroup(markers);
  map.fitBounds(group.getBounds().pad(0.2));
}

loadPosts().catch(() => {
  mapMessage.textContent = "投稿を読み込めませんでした。";
});
