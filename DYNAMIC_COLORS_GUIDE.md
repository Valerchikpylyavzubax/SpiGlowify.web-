# 🎨 Динамічна система кольорів Spicetify

## Огляд

Система автоматично витягує домінантні кольори з обкладинки пісні та застосовує їх до всієї сторінки, включаючи касету, прогресбар, кільце оцінки та фон.

---

## Як це працює

### 1️⃣ Витягування кольорів з обкладинки

```javascript
// Завантажуємо зображення на canvas
const canvas = document.createElement("canvas");
canvas.width = 50;
canvas.height = 50;
const ctx = canvas.getContext("2d");
ctx.drawImage(img, 0, 0, 50, 50);

// Отримуємо дані пікселів
const imageData = ctx.getImageData(0, 0, 50, 50).data;

// Рахуємо кольори та обираємо найпопулярніші
const colors = {};
for (let i = 0; i < imageData.length; i += 4) {
  const hex = `#${...}`;
  colors[hex] = (colors[hex] || 0) + 1;
}
```

### 2️⃣ Застосування кольорів до CSS змінних

```javascript
applyTrackColors(primary, secondary, accent);

// Встановлює в :root
--track-primary: #d529a4;
--track-secondary: #ff4b99;
--track-accent: #ffc9ea;
--track-primary-dark: #a81f7c;  // затемнена
--track-primary-light: #e85ab6; // світліша
```

### 3️⃣ CSS використання

```css
/* Касета */
.cassette-player {
  background: linear-gradient(
    165deg,
    color-mix(in srgb, var(--track-primary) 15%, rgba(...)),
    color-mix(in srgb, var(--track-primary-dark) 10%, rgba(...))
  );
  border: 1px solid color-mix(in srgb, var(--track-accent) 40%, ...);
}

/* Кільце оцінки */
.score-ring {
  background: conic-gradient(
    var(--track-primary) calc(var(--score) * 1%),
    rgba(255, 255, 255, 0.12) 0
  );
}

/* Прогресбар */
.progress-line i {
  background: linear-gradient(
    135deg,
    var(--track-primary),
    var(--track-accent)
  );
}
```

---

## Динамічні елементи

| Елемент           | Кольор           | Описання                |
| ----------------- | ---------------- | ----------------------- |
| Касета фон        | primary + dark   | Фон касети з градієнтом |
| Касета бордер     | accent           | Бордер касети           |
| Касета label      | primary          | Лейбл на касеті         |
| Касета хвилі      | primary → accent | Хвилі LED               |
| Score ring        | primary          | Кільце оцінки пісні     |
| Прогресбар        | primary → accent | Заповнення прогресбара  |
| Track info        | primary (8%)     | Фон панелі інформації   |
| Track info border | accent (25%)     | Бордер панелі           |

---

## Ефект наведення (Hover)

Коли користувач наводить мишку на пісню в списку:

```javascript
node.addEventListener("mouseenter", function () {
  const track = tracks[index];
  if (track && track.cover) {
    extractColorsFromImage(track.cover).then((colors) => {
      applyTrackColors(colors.primary, colors.secondary, colors.accent);
    });
  }
});
```

**Результат**: Касета та весь інтерфейс змінює кольори одразу!

---

## Плавна анімація

Всі елементи мають переходу:

```css
transition: all 0.6s ease;
```

Це створює плавний ефект при переході між піснями.

---

## Приклади

### Червона обкладинка

```
Касета: червона з чорним бордером
Прогресбар: червоний → світлівіший червоний
Score ring: червона окружність
Фон: слабо червона тонування
```

### Синя обкладинка

```
Касета: синя з ліловим бордером
Прогресбар: синій → блакитний
Score ring: синя окружність
Фон: слабо синя тонування
```

### Радужна обкладинка

```
Касета: мікс найпопулярніших кольорів
Прогресбар: градієнт з 2 вибраних кольорів
Score ring: основний колір
Фон: поміркований вплив основного кольору
```

---

## Файли

- **JavaScript**: `music/static/music/js/theme.js` (рядки 1-120)
  - `extractColorsFromImage(imageUrl)` - витягує кольори з PNG/JPG
  - `applyTrackColors(primary, secondary, accent)` - встановлює CSS змінні
  - `resetTrackColors()` - скидає до стандартних
  - `shadeColor(color, percent)` - змінює яскравість кольору

- **CSS**: `music/static/music/css/style.css`
  - CSS змінні в `:root` (рядок ~50)
  - Стилі касети (рядки ~800-950)
  - Стилі score-ring (рядки ~752-790)
  - Стилі progress-line (рядки ~572-590)

- **HTML**: `music/templates/music/track_detail.html`
  - `.track-cover` - елемент з обкладинкою (рядок ~6)
  - `.cassette-player` - касета (рядок ~33)
  - `.score-ring` - кільце оцінки (рядок ~21)

---

## Технічні деталі

### Canvas API

Використовуємо для аналізу зображення:

- Розміром 50x50px (достатньо для витягування основних кольорів)
- `crossOrigin = "Anonymous"` для зовнішніх зображень
- Помилка: повертаємо стандартні кольори (#d529a4)

### color-mix() CSS функція

Змішуємо динамічні та статичні кольори:

```css
color-mix(in srgb, var(--track-primary) 15%, rgba(30, 16, 30, 0.96))
```

- 15% динамічного кольору
- 85% статичного кольору

### Переходи

```css
transition: all 0.6s ease;
```

- Забезпечує плавну анімацію
- 0.6s = достатньо часу для помітного ефекту
- `ease` = природний характер руху

---

## Можливості розширення

1. **Більш складна аналізація кольорів**: Використати бібліотеку `vibrant.js` для кращого розпізнавання палітри
2. **Еффект на главной странице**: Витягувати кольори для кожної пісні в списку
3. **Збереження вподобань**: Запам'ятати улюблені кольори користувача
4. **Обробка контрастності**: Автоматично вибирати світлий/темний текст на основі фону
5. **Анімовані фони**: Використати витягнуті кольори для динамічних градієнтів фону

---

## Налаштування

Змінити палітру можна прямо в CSS:

```css
:root {
  --track-primary: #d529a4; /* основний */
  --track-secondary: #ff4b99; /* вторинний */
  --track-accent: #ffc9ea; /* акцент */
}
```

Або програмно:

```javascript
applyTrackColors("#ff0000", "#00ff00", "#0000ff");
```

---

## Підтримувані формати

- ✅ PNG
- ✅ JPG/JPEG
- ✅ WebP
- ✅ GIF
- ✅ SVG (через canvas)

---

Насолоджуйтесь динамічною системою кольорів! 🎨✨
