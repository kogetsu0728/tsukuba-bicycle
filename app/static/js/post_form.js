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

async function loadCautionTypes() {
  const response = await fetch(form.dataset.cautionTypesUrl);
  const cautionTypes = await response.json();

  cautionTypesElement.innerHTML = cautionTypes.map((cautionType) => `
    <label class="checkbox-item">
      <input type="checkbox" name="caution_type_ids[]" value="${cautionType.id}">
      ${cautionType.name}
    </label>
  `).join("");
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
