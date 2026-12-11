(() => {
    const form = document.querySelector(".response-form__fields");
    const preview = document.querySelector(".card-preview");
    if (!form || !preview) {
        return;
    }

    const nameInput = form.elements.namedItem("name");
    const messageInput = form.elements.namedItem("message");
    const imageInput = form.elements.namedItem("optional_image");
    const themeInput = form.elements.namedItem("card_theme");
    const previewName = preview.querySelector("[data-preview-name]");
    const previewMessage = preview.querySelector("[data-preview-message]");
    const previewImage = preview.querySelector("[data-preview-image]");
    const previewCard = preview.querySelector(".card-preview__card");
    const previewTheme = preview.querySelector(".card-preview__theme");
    const themeImages = new Map(
        [...preview.querySelectorAll("[data-theme-id]")].map((theme) => [
            theme.dataset.themeId,
            {
                imagePath: theme.dataset.imageSrc,
                name: theme.dataset.themeName,
            },
        ]),
    );
    let imageObjectUrl = null;

    const updateText = () => {
        previewName.textContent = nameInput.value.trim() || "Your name";
        previewMessage.textContent = messageInput.value || "Your message will appear here.";
    };

    const updateImage = () => {
        if (imageObjectUrl) {
            URL.revokeObjectURL(imageObjectUrl);
            imageObjectUrl = null;
        }

        const [file] = imageInput.files;
        if (!file) {
            previewImage.hidden = true;
            previewImage.removeAttribute("src");
            return;
        }

        imageObjectUrl = URL.createObjectURL(file);
        previewImage.src = imageObjectUrl;
        previewImage.hidden = false;
    };

    const updateTheme = () => {
        const theme = themeImages.get(themeInput.value);
        if (theme && theme.imagePath) {
            previewTheme.src = theme.imagePath;
            previewTheme.hidden = false;
        } else {
            previewTheme.hidden = true;
            previewTheme.removeAttribute("src");
        }

        if (theme) {
            previewCard.dataset.theme = theme.name;
        } else {
            delete previewCard.dataset.theme;
        }
    };

    nameInput.addEventListener("input", updateText);
    messageInput.addEventListener("input", updateText);
    imageInput.addEventListener("change", updateImage);
    themeInput.addEventListener("change", updateTheme);
    window.addEventListener("pagehide", () => {
        if (imageObjectUrl) {
            URL.revokeObjectURL(imageObjectUrl);
        }
    }, { once: true });

    updateText();
    updateImage();
    updateTheme();
})();
