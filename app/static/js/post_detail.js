const detail = document.querySelector("#post-detail");
const message = document.querySelector("#detail-message");
let photoDialog;
let expandedPhoto;

/** 指定されたタグ、文字、CSSクラスを持つHTML要素を作る。 */
function createTextElement(tagName, text, className = "") {
  const element = document.createElement(tagName);
  element.textContent = text;

  if (className) {
    element.className = className;
  }

  return element;
}

/** 投稿写真を表示し、クリックで拡大できるボタンを作る。 */
function createPhoto(photoPath) {
  const button = document.createElement("button");
  button.className = "post-photo-button";
  button.type = "button";
  button.setAttribute("aria-label", "写真を拡大する");

  const image = document.createElement("img");
  image.className = "post-photo";
  image.src = photoPath;
  image.alt = "投稿写真";

  button.append(image);
  button.addEventListener("click", () => openPhotoDialog(photoPath));

  return button;
}

/** 写真を拡大表示するダイアログを作り、画面に追加する。 */
function createPhotoDialog() {
  photoDialog = document.createElement("div");
  photoDialog.className = "photo-dialog";
  photoDialog.hidden = true;

  const closeButton = document.createElement("button");
  closeButton.className = "photo-dialog-close";
  closeButton.type = "button";
  closeButton.setAttribute("aria-label", "拡大写真を閉じる");
  closeButton.textContent = "×";

  expandedPhoto = document.createElement("img");
  expandedPhoto.className = "photo-dialog-image";
  expandedPhoto.alt = "拡大した投稿写真";

  photoDialog.append(closeButton, expandedPhoto);
  document.body.append(photoDialog);

  closeButton.addEventListener("click", closePhotoDialog);

  // 拡大写真の外側をクリックしたときもダイアログを閉じる。
  photoDialog.addEventListener("click", (event) => {
    if (event.target === photoDialog) {
      closePhotoDialog();
    }
  });
}

/** 指定された写真をダイアログで拡大表示する。 */
function openPhotoDialog(photoPath) {
  if (!photoDialog) {
    createPhotoDialog();
  }

  expandedPhoto.src = photoPath;
  photoDialog.hidden = false;
  document.body.classList.add("has-photo-dialog");
}

/** 写真の拡大表示を閉じて元の画面に戻す。 */
function closePhotoDialog() {
  if (!photoDialog) {
    return;
  }

  photoDialog.hidden = true;
  expandedPhoto.removeAttribute("src");
  document.body.classList.remove("has-photo-dialog");
}

/** 投稿の日時、注意種別、本文、写真を詳細画面に表示する。 */
function renderPost(post) {
  const photoGrid = document.createElement("div");
  photoGrid.className = "photo-grid";
  photoGrid.replaceChildren(...post.photos.map(createPhoto));

  const cautions = document.createElement("div");
  cautions.className = "caution-chip-list";
  cautions.replaceChildren(
    ...post.cautions.map((caution) => createTextElement("span", caution, "caution-chip")),
  );

  detail.replaceChildren(
    createTextElement("p", post.posted_at, "post-date"),
    cautions,
    createTextElement("p", post.body, "post-body"),
    photoGrid,
  );
}

/** 投稿詳細APIから投稿を取得して画面に表示する。 */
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

// Escapeキーでも写真の拡大表示を閉じられるようにする。
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && photoDialog && !photoDialog.hidden) {
    closePhotoDialog();
  }
});
