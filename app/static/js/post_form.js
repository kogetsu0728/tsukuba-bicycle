const form = document.querySelector("#post-form");
const cautionTypesElement = document.querySelector("#caution-types");
const formMessage = document.querySelector("#form-message");

/** 投稿画面に現在の処理状況やエラーを表示する。 */
function setMessage(message) {
  formMessage.textContent = message;
}

/** 注意種別を選ぶためのチェックボックスを作る。 */
function createCautionCheckbox(cautionType) {
  const label = document.createElement("label");
  label.className = "checkbox-item";

  const input = document.createElement("input");
  input.type = "checkbox";
  input.name = "caution_type_ids[]";
  input.value = cautionType.id;

  label.append(input, cautionType.name);
  return label;
}

/** 注意種別一覧APIから選択肢を取得して画面に表示する。 */
async function loadCautionTypes() {
  const response = await fetch(form.dataset.cautionTypesUrl);
  const cautionTypes = await response.json();

  cautionTypesElement.replaceChildren(...cautionTypes.map(createCautionCheckbox));
}

/** ブラウザの位置情報機能を使い、現在地の取得結果を返す。 */
function getCurrentPosition() {
  return new Promise((resolve, reject) => {
    if (!navigator.geolocation) {
      reject(new Error("geolocation unavailable"));
      return;
    }

    navigator.geolocation.getCurrentPosition(resolve, reject, {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 0,
    });
  });
}

/** 投稿フォームの入力値と現在地をAPIへ送信する。 */
async function submitPost(event) {
  event.preventDefault();
  setMessage("現在地を取得しています。");

  let position;
  try {
    position = await getCurrentPosition();
  } catch {
    setMessage("現在地を取得できませんでした。位置情報を許可してください。");
    return;
  }

  const formData = new FormData(form);
  formData.set("latitude", position.coords.latitude);
  formData.set("longitude", position.coords.longitude);

  setMessage("投稿しています。");
  const response = await fetch(form.dataset.postsUrl, {
    method: "POST",
    body: formData,
  });
  const data = await response.json();

  if (!response.ok) {
    setMessage(data.error || "投稿できませんでした。");
    return;
  }

  window.location.href = form.dataset.postsPageUrl;
}

loadCautionTypes().catch(() => {
  setMessage("注意種別を読み込めませんでした。");
});

form.addEventListener("submit", submitPost);
