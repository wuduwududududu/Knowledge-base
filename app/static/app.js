async function refreshDocuments() {
  const container = document.getElementById("document-list");
  const response = await fetch("/documents");
  const documents = await response.json();
  if (!documents.length) {
    container.innerHTML = "<p>暂无文档，请先上传。</p>";
    return;
  }
  container.innerHTML = documents.map((doc) => `
    <article class="document-item">
      <strong>${doc.filename}</strong>
      <span>${doc.category}</span>
      <span>${doc.chunk_count} 个切片</span>
    </article>
  `).join("");
}

document.getElementById("upload-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const fileInput = document.getElementById("file-input");
  const status = document.getElementById("upload-status");
  if (!fileInput.files.length) {
    status.textContent = "请选择文件";
    return;
  }

  status.textContent = "上传处理中...";
  const formData = new FormData();
  formData.append("file", fileInput.files[0]);

  const response = await fetch("/upload", {
    method: "POST",
    body: formData,
  });
  const data = await response.json();

  if (!response.ok) {
    status.textContent = data.detail || "上传失败";
    return;
  }

  status.textContent = `上传成功：${data.filename}，分类 ${data.category}，切片 ${data.chunk_count} 个`;
  fileInput.value = "";
  refreshDocuments();
});

document.getElementById("ask-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const textarea = document.getElementById("question-input");
  const status = document.getElementById("ask-status");
  const answerBox = document.getElementById("answer-box");
  const category = document.getElementById("answer-category");
  const answerText = document.getElementById("answer-text");
  const sources = document.getElementById("answer-sources");

  status.textContent = "正在检索和生成回答...";
  answerBox.classList.add("hidden");

  const response = await fetch("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question: textarea.value }),
  });
  const data = await response.json();
  if (!response.ok) {
    status.textContent = data.detail || "问答失败";
    return;
  }

  category.textContent = data.category;
  answerText.textContent = data.answer;
  sources.innerHTML = data.sources.length
    ? data.sources.map((item) => `
      <article class="source-item">
        <strong>${item.document_name} / 片段 ${item.chunk_index + 1}</strong>
        <span>分类：${item.category}，相似度：${item.score}</span>
        <span>${item.content}</span>
      </article>
    `).join("")
    : "<p>本次回答没有可用来源。</p>";
  answerBox.classList.remove("hidden");
  status.textContent = data.fallback ? "未命中足够依据，已返回兜底回答" : "问答完成";
});
