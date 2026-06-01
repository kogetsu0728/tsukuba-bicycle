const detail = document.querySelector("#post-detail");
const message = document.querySelector("#detail-message");

function createTextElement(tagName, text, className = "") {
  const element = document.createElement(tagName);
  element.textContent = text;

  if (className) {
    element.className = className;
  }

  return element;
}

function createPhoto(photoPath) {
  const image = document.createElement("img");
  image.className = "post-photo";
  image.src = photoPath;
  image.alt = "投稿写真";
  return image;
}

function renderPost(post) {
  const photoGrid = document.createElement("div");
  photoGrid.className = "photo-grid";
  photoGrid.replaceChildren(...post.photos.map(createPhoto));

  detail.replaceChildren(
    createTextElement("p", post.posted_at, "post-date"),
    createTextElement("p", post.body, "post-body"),
    createTextElement("p", `注意種別: ${post.cautions.join(", ")}`),
    createTextElement("p", `緯度: ${post.latitude}`),
    createTextElement("p", `経度: ${post.longitude}`),
    photoGrid,
  );
}

async function loadPost() {
  const response = await fetch(detail.dataset.postUrl);

  if (response.status === 404) {
    message.textContent = "投稿が見つかりません。";
    return;
  }

  const post = await response.json();
  renderPost(post);
}

loadPost().catch(() => {
  message.textContent = "投稿を読み込めませんでした。";
});
