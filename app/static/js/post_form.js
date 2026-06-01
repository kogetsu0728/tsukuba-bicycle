const form = document.querySelector("#post-form");
const cautionTypesElement = document.querySelector("#caution-types");
const latitudeInput = document.querySelector("#latitude");
const longitudeInput = document.querySelector("#longitude");
const getLocationButton = document.querySelector("#get-location-button");
const useTestLocationButton = document.querySelector("#use-test-location-button");
const formMessage = document.querySelector("#form-message");

function setMessage(message) {
  formMessage.textContent = message;
}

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

async function loadCautionTypes() {
  const response = await fetch(form.dataset.cautionTypesUrl);
  const cautionTypes = await response.json();

  cautionTypesElement.replaceChildren(...cautionTypes.map(createCautionCheckbox));
}

function setTestLocation() {
  latitudeInput.value = "36.083";
  longitudeInput.value = "140.110";
  setMessage("固定座標を入力しました。");
}

function getLocation() {
  if (!navigator.geolocation) {
    setMessage("このブラウザでは現在地を取得できません。");
    return;
  }

  setMessage("現在地を取得しています。");
  navigator.geolocation.getCurrentPosition(
    (position) => {
      latitudeInput.value = position.coords.latitude;
      longitudeInput.value = position.coords.longitude;
      setMessage("現在地を入力しました。");
    },
    () => {
      setMessage("現在地を取得できませんでした。固定座標も利用できます。");
    },
  );
}

async function submitPost(event) {
  event.preventDefault();
  setMessage("投稿しています。");

  const formData = new FormData(form);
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

getLocationButton.addEventListener("click", getLocation);
useTestLocationButton.addEventListener("click", setTestLocation);
form.addEventListener("submit", submitPost);
