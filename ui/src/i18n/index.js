import english from "../../public/i18n/en/translation.json";

export async function loadLanguage(browserLanguage = "en") {
  const [language, region] = browserLanguage.toLowerCase().split(/[-_]/);
  let locale = language === "pt" && region === "br" ? "pt-BR" : language;
  const messages = { en: english };

  if (locale !== "en") {
    const catalog = locale === "pt-BR" ? "pt_BR" : locale;
    try {
      const localized = await import(
        /* webpackChunkName: "lang-[request]" */ `../../public/i18n/${catalog}/translation.json`
      );
      messages[locale] = localized.default;
    } catch (error) {
      console.warn(
        `Cannot import ${catalog} language messages, falling back to English.`,
        error
      );
      locale = "en";
    }
  }

  return { locale, fallbackLocale: "en", messages };
}
