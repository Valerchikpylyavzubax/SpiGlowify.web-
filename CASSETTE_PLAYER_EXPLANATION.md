# 🎙️ Пояснення коду касети (Cassette Player)

## Як працює касета в Spicetify?

### 📍 HTML структура касети

Касета знаходиться в `music/templates/music/track_detail.html` (рядки 33-80).

```html
<div class="custom-audio cassette-player" data-audio-player>
  <audio id="detailAudio" src="{{ track.audio_file.url }}"></audio>
  <div class="cassette-body">
    <!-- Касета з катушками, стрічкою, хвилями -->
  </div>
  <div class="cassette-controls">
    <!-- Кнопки та прогресбар -->
  </div>
</div>
```

### 🎵 JavaScript логіка (music/static/music/js/theme.js)

#### 1. **Ініціалізація касети** (рядки 42-119)

```javascript
const detailAudio = document.getElementById("detailAudio"); // аудіо елемент
const detailPlayer = document.querySelector("[data-audio-player]"); // контейнер касети
```

#### 2. **Компоненти касети**

| Компонент               | Функція              | Код                                                  |
| ----------------------- | -------------------- | ---------------------------------------------------- |
| `playButton`            | Play/Pause кнопка    | Змінює `textContent` на "PLAY" або "PAUSE"           |
| `reelLeft`, `reelRight` | Лівa і права катушка | Обертаються при проігруванні (CSS клас `is-playing`) |
| `tapeRibbon`            | Стрічка касети       | Змінює прозорість: від 0.85 до 0.60 при проігруванні |
| `progressNode`          | Индикатор прогресу   | `<i>` тег, який заповнюється по ширині (0-100%)      |
| `seekNode`              | Прогресбар           | Дозволяє клікати/перетягувати для перематування      |
| `volumeNode`            | Регулятор гучності   | `<input type="range">` для контролю гучності         |
| `cassetteWaveBars`      | Хвилі на касеті      | 24 `<i>` тега, які показують рівень звуку            |

#### 3. **События аудіо**

**`loadedmetadata`** - коли завантажились метадані (дитрація)

```javascript
detailAudio.addEventListener("loadedmetadata", function () {
  totalTimeNode.textContent = formatTime(detailAudio.duration); // показує загальний час
});
```

**`timeupdate`** - оновлюється 60+ разів за секунду під час проігрування

```javascript
detailAudio.addEventListener("timeupdate", function () {
  currentTimeNode.textContent = formatTime(detailAudio.currentTime); // поточний час

  const ratio = detailAudio.currentTime / detailAudio.duration;
  progressNode.style.width = `${ratio * 100}%`; // прогресбар

  // Анімація катушок касети
  const leftSize = 56 - ratio * 20; // ліва катушка звужується
  const rightSize = 36 + ratio * 20; // права катушка розширюється
  reelLeft.style.boxShadow = `inset 0 0 0 ${Math.max(leftSize, 16)}px ...`;
  reelRight.style.boxShadow = `inset 0 0 0 ${Math.max(rightSize, 16)}px ...`;

  // Стрічка касети бліді зі часом
  tapeRibbon.style.opacity = `${0.85 - ratio * 0.25}`;
});
```

#### 4. **Функції управління**

**Play/Pause**

```javascript
playButton?.addEventListener("click", function () {
  if (detailAudio.paused) {
    detailAudio.play();
    playButton.textContent = "PAUSE";
    reelLeft?.classList.add("is-playing"); // запуск анімації обертання
    reelRight?.classList.add("is-playing");
  } else {
    detailAudio.pause();
    playButton.textContent = "PLAY";
    reelLeft?.classList.remove("is-playing");
    reelRight?.classList.remove("is-playing");
  }
});
```

**Перематування (НОВОЕ - ДОДАНО)**

```javascript
// Функція для перематування аудіо
const seek = (event) => {
  const rect = seekNode.getBoundingClientRect(); // розміри прогресбара
  const clientX = event.touches ? event.touches[0].clientX : event.clientX; // позиція мишки/пальця
  const ratio = (clientX - rect.left) / rect.width; // відсоток від початку (0-1)

  if (detailAudio.duration > 0) {
    detailAudio.currentTime =
      detailAudio.duration * Math.max(0, Math.min(1, ratio));
  }
};
```

**Мишка + Клавіатура (НОВОЕ)**

```javascript
let isDragging = false;

// Коли натискаємо на прогресбар
seekNode?.addEventListener("mousedown", () => {
  isDragging = true; // почали перетягувати
});

// Коли рухаємо мишку
document.addEventListener("mousemove", (event) => {
  if (isDragging) seek(event); // перематуємо під час руху
});

// Коли відпускаємо
document.addEventListener("mouseup", () => {
  isDragging = false; // закінчили перетягувати
});
```

**Сенсор (мобільні) (НОВОЕ)**

```javascript
// Аналогічно для сенсорного екрану
seekNode?.addEventListener("touchstart", () => {
  isDragging = true;
});
document.addEventListener("touchmove", (event) => {
  if (isDragging) seek(event);
});
document.addEventListener("touchend", () => {
  isDragging = false;
});
```

#### 5. **LED метр (Індикатор рівня звуку)**

```javascript
const paintLed = () => {
  // Обчислюємо енергію на основі гучності і випадковості
  const energy = detailAudio.paused
    ? 0
    : Math.min(1, detailAudio.volume * 0.55 + Math.random() * 0.55);

  // Забарвлюємо LED бари залежно від енергії
  ledBars.forEach((bar, index) => {
    if (index < activeCount) {
      if (index < 9)
        bar.classList.add("active-low"); // червоні
      else if (index < 13)
        bar.classList.add("active-mid"); // жовті
      else bar.classList.add("active-high"); // зелені
    }
  });

  // Анімуємо хвилі на касеті
  cassetteWaveBars.forEach((bar) => {
    const local = Math.max(
      8,
      Math.min(95, Math.round(Math.random() * 70 + energy * 35)),
    );
    bar.style.height = `${local}%`; // висота залежить від енергії
  });

  ledAnimation = requestAnimationFrame(paintLed); // циклічна анімація
};
```

#### 6. **Збереження часу в Highlight**

Коли створюємо момент "виділеного часу" в пісні:

```javascript
if (hiddenTimestamp) {
  hiddenTimestamp.value = formatTime(detailAudio.currentTime);
}
```

---

## 🎨 CSS для касети

Касета використовує CSS анімації (`music/static/music/css/style.css`):

- **`@keyframes reel-rotate`** - обертання катушок
- **`is-playing`** - клас для запуску анімації
- **`active-low`, `active-mid`, `active-high`** - кольори LED барів

---

## 📱 Керування касетою

| Дія                              | Результат                             |
| -------------------------------- | ------------------------------------- |
| **Клік на PLAY**                 | Запуск/пауза музики + анімація касети |
| **Клік на прогресбарі**          | Перехід на цей момент музики          |
| **Перетягування по прогресбарі** | Плавне перематування (НОВОЕ)          |
| **Сенсорне перетягування**       | Те саме на мобільних (НОВОЕ)          |
| **Регулятор гучності**           | Контроль гучності від 0 до 100%       |

---

## ✅ Що було виправлено

**Раніше:** Касета мала лише простий клік на прогресбарі  
**Тепер:** Повна підтримка:

- ✅ Перетягування мишею
- ✅ Сенсорне перетягування (мобільні)
- ✅ Плавне перематування музики

Насолоджуйтесь касетою! 🎵🎙️
