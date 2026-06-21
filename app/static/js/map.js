const mapElement = document.querySelector("#map");
const mapMessage = document.querySelector("#map-message");
const legendButtons = document.querySelectorAll(".legend-item");
const postCountElement = document.querySelector("#post-count");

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

/** 画面に表示する文字列をHTMLとして安全な形に変換する。 */
function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

/** 投稿の注意種別から地図ピンに付けるCSSクラスを決める。 */
function markerClassName(post) {
  const markerCaution = markerCautionPriority.find((caution) =>
    post.cautions.includes(caution),
  );
  return cautionClassNames[markerCaution] || "caution-default";
}

/** 投稿の注意種別に合ったLeafletの地図ピンを作る。 */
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

/** 選択中の注意種別に合う投稿だけを返す。 */
function filteredPosts() {
  if (!selectedCaution) {
    return allPosts;
  }
  return allPosts.filter((post) => post.cautions.includes(selectedCaution));
}

/** 投稿を地図ピンとして表示し、すべてのピンが見える範囲に地図を動かす。 */
function renderPosts() {
  const posts = filteredPosts();
  markersLayer.clearLayers();
  mapMessage.textContent = "";

  // 投稿件数を表示
  postCountElement.textContent = selectedCaution
    ? `${selectedCaution}: ${posts.length}件`
    : `投稿: ${posts.length}件`;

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

/** 選択中の注意種別に合わせて凡例ボタンの見た目と状態を更新する。 */
function updateLegendButtons() {
  legendButtons.forEach((button) => {
    const isActive = button.dataset.caution === selectedCaution;
    button.classList.toggle("is-active", isActive);
    button.setAttribute("aria-pressed", isActive ? "true" : "false");
  });
}

/** 投稿一覧APIから投稿を取得して地図に表示する。 */
async function loadPosts() {
  const response = await fetch(mapElement.dataset.postsUrl);
  allPosts = await response.json();
  renderPosts();
}

legendButtons.forEach((button) => {
  button.setAttribute("aria-pressed", "false");

  // 同じ凡例をもう一度押したときは、絞り込みを解除する。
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

const currentLocationButton = document.getElementById("currentLocationBtn");

currentLocationButton.addEventListener("click", () => {
  navigator.geolocation.getCurrentPosition(
    (position) => {
      const lat = position.coords.latitude;
      const lng = position.coords.longitude;

      map.setView([lat, lng], 20);
      L.marker([lat, lng])
        .addTo(markersLayer)
        .bindPopup("現在地")
        .openPopup();
    },
    () => {
      mapMessage.textContent = "現在地を取得できませんでした。";
    }
  );
});
