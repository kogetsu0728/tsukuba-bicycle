const list = document.querySelector("#posts-list");
const message = document.querySelector("#posts-message");

function createTextElement(tagName, text, className = "") {
  const element = document.createElement(tagName);
  element.textContent = text;

  if (className) {
    element.className = className;
  }

  return element;
}

function createPostCard(post) {
  const article = document.createElement("article");
  article.className = "post-card";

  const heading = document.createElement("h2");
  const link = document.createElement("a");
  link.href = `/posts/${post.id}`;
  link.textContent = post.body;
  heading.append(link);

  const meta = document.createElement("div");
  meta.className = "post-meta";
  meta.append(
    createTextElement("span", post.posted_at),
    createTextElement("span", `写真 ${post.photos.length}枚`),
  );

  const cautions = document.createElement("div");
  cautions.className = "caution-chip-list";
  cautions.replaceChildren(
    ...post.cautions.map((caution) => createTextElement("span", caution, "caution-chip")),
  );

  article.append(heading, meta, cautions);

  return article;
}

async function loadPosts() {
  const response = await fetch(list.dataset.postsUrl);
  const posts = await response.json();

  if (posts.length === 0) {
    message.textContent = "投稿はまだありません。";
    return;
  }

  list.replaceChildren(...posts.map(createPostCard));
}

loadPosts().catch(() => {
  message.textContent = "投稿を読み込めませんでした。";
});
