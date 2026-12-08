// promptlib Web 版前端逻辑
let allData = {};        // 全部提示词数据
let activeCategory = null; // 当前选中的分类

// 加载全部数据
async function loadData() {
  const res = await fetch('/api/prompts');
  allData = await res.json();
  renderCategories();
  renderPrompts(null);
}

// 渲染左侧分类列表
function renderCategories() {
  const list = document.getElementById('categoryList');
  list.innerHTML = '';

  // 添加"全部"入口
  const allLi = document.createElement('li');
  allLi.innerHTML = `全部 <span class="count">${totalCount()}</span>`;
  allLi.dataset.category = '';
  allLi.onclick = () => selectCategory(null, allLi);
  if (activeCategory === null) allLi.classList.add('active');
  list.appendChild(allLi);

  for (const [category, prompts] of Object.entries(allData)) {
    const li = document.createElement('li');
    li.innerHTML = `${category} <span class="count">${prompts.length}</span>`;
    li.dataset.category = category;
    li.onclick = () => selectCategory(category, li);
    if (activeCategory === category) li.classList.add('active');
    list.appendChild(li);
  }
}

function totalCount() {
  return Object.values(allData).reduce((s, arr) => s + arr.length, 0);
}

function selectCategory(category, li) {
  activeCategory = category;
  document.querySelectorAll('#categoryList li').forEach(el => el.classList.remove('active'));
  if (li) li.classList.add('active');
  renderPrompts(category);
}

// 渲染提示词卡片
function renderPrompts(category) {
  const container = document.getElementById('promptList');
  const empty = document.getElementById('emptyState');
  container.innerHTML = '';

  let items = [];
  if (category === null) {
    for (const [cat, prompts] of Object.entries(allData)) {
      prompts.forEach(p => items.push({ category: cat, ...p }));
    }
  } else if (allData[category]) {
    allData[category].forEach(p => items.push({ category, ...p }));
  }

  if (items.length === 0) {
    empty.style.display = 'block';
    empty.textContent = '暂无提示词';
    return;
  }
  empty.style.display = 'none';

  items.forEach(p => {
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
      <span class="cat-tag">${escapeHtml(p.category)}</span>
      <h3>${escapeHtml(p.title)}</h3>
      <p class="desc">${escapeHtml(p.description || '')}</p>
      <div class="prompt">${escapeHtml(p.prompt)}</div>
      <button class="copy-btn" onclick="copyPrompt(this)">复制提示词</button>
    `;
    container.appendChild(card);
  });
}

// 搜索
let searchTimer = null;
document.getElementById('searchInput').addEventListener('input', (e) => {
  clearTimeout(searchTimer);
  const kw = e.target.value.trim();
  searchTimer = setTimeout(() => doSearch(kw), 250);
});

document.getElementById('clearBtn').addEventListener('click', () => {
  document.getElementById('searchInput').value = '';
  renderCategories();
  renderPrompts(activeCategory);
});

async function doSearch(keyword) {
  const container = document.getElementById('promptList');
  const empty = document.getElementById('emptyState');
  if (!keyword) {
    renderCategories();
    renderPrompts(activeCategory);
    return;
  }
  const res = await fetch('/api/search?q=' + encodeURIComponent(keyword));
  const results = await res.json();
  container.innerHTML = '';
  if (results.length === 0) {
    empty.style.display = 'block';
    empty.textContent = '没有找到相关提示词';
    return;
  }
  empty.style.display = 'none';
  results.forEach(p => {
    const card = document.createElement('div');
    card.className = 'card';
    card.innerHTML = `
      <span class="cat-tag">${escapeHtml(p.category)}</span>
      <h3>${escapeHtml(p.title)}</h3>
      <p class="desc">${escapeHtml(p.description || '')}</p>
      <div class="prompt">${escapeHtml(p.prompt)}</div>
      <button class="copy-btn" onclick="copyPrompt(this)">复制提示词</button>
    `;
    container.appendChild(card);
  });
}

// 复制
async function copyPrompt(btn) {
  const promptText = btn.parentElement.querySelector('.prompt').textContent;
  try {
    await navigator.clipboard.writeText(promptText);
    showToast('✅ 已复制到剪贴板');
  } catch (e) {
    // 降级方案
    const textarea = document.createElement('textarea');
    textarea.value = promptText;
    document.body.appendChild(textarea);
    textarea.select();
    document.execCommand('copy');
    document.body.removeChild(textarea);
    showToast('✅ 已复制到剪贴板');
  }
}

function showToast(msg) {
  const toast = document.getElementById('toast');
  toast.textContent = msg;
  toast.classList.add('show');
  setTimeout(() => toast.classList.remove('show'), 1800);
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

// 初始化
loadData();
