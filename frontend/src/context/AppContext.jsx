import React, { createContext, useCallback, useContext, useEffect, useState } from "react";
import { api, getStoredClientToken, isDemoModeActive, setDemoModeActive } from "../services/api";
import { translate } from "../translations";

const AppContext = createContext(null);

export function AppProvider({ children }) {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState("home");
  const [languageCode, setLanguageCode] = useState(() => localStorage.getItem("dhanadisha_lang") || "en");
  const [textSize, setTextSize] = useState(() => localStorage.getItem("dhanadisha_text_size") || "medium");
  const [highContrast, setHighContrast] = useState(() => localStorage.getItem("dhanadisha_high_contrast") === "true");
  const [explanationMode, setExplanationMode] = useState(() => localStorage.getItem("dhanadisha_exp_mode") || "simple");
  const [audioEnabled, setAudioEnabled] = useState(true);
  const [isOffline, setIsOffline] = useState(!navigator.onLine);
  const [demoMode, setDemoMode] = useState(isDemoModeActive());
  const [toast, setToast] = useState(null);
  const [selectedLessonSlug, setSelectedLessonSlug] = useState(null);

  const showToast = useCallback((message, type = "success") => {
    setToast({ message, type, id: Date.now() });
    setTimeout(() => setToast(null), 4000);
  }, []);

  const loadProfile = useCallback(async () => {
    setLoading(true);
    try {
      const data = await api.getProfile();
      setProfile(data);
      if (data?.language_preference) {
        setLanguageCode(data.language_preference.language_code || "en");
        setTextSize(data.language_preference.text_size || "medium");
        setHighContrast(Boolean(data.language_preference.high_contrast));
        setExplanationMode(data.language_preference.explanation_mode || "simple");
        setAudioEnabled(Boolean(data.language_preference.audio_enabled));
      }
    } catch (err) {
      showToast(err.message || "Could not load profile", "error");
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    getStoredClientToken();
    loadProfile();
    const onOnline = () => setIsOffline(false);
    const onOffline = () => setIsOffline(true);
    window.addEventListener("online", onOnline);
    window.addEventListener("offline", onOffline);
    return () => {
      window.removeEventListener("online", onOnline);
      window.removeEventListener("offline", onOffline);
    };
  }, [loadProfile]);

  const updatePreferences = async (updates) => {
    if (updates.language_code) {
      setLanguageCode(updates.language_code);
      localStorage.setItem("dhanadisha_lang", updates.language_code);
    }
    if (updates.text_size) {
      setTextSize(updates.text_size);
      localStorage.setItem("dhanadisha_text_size", updates.text_size);
    }
    if (updates.high_contrast !== undefined) {
      setHighContrast(updates.high_contrast);
      localStorage.setItem("dhanadisha_high_contrast", String(updates.high_contrast));
    }
    if (updates.explanation_mode) {
      setExplanationMode(updates.explanation_mode);
      localStorage.setItem("dhanadisha_exp_mode", updates.explanation_mode);
    }
    if (updates.audio_enabled !== undefined) setAudioEnabled(updates.audio_enabled);

    try {
      await api.updateLanguagePrefs(updates);
      showToast("Preferences updated");
    } catch {
      // Saved locally even if offline
    }
  };

  const toggleDemoMode = async (enable) => {
    setDemoModeActive(enable);
    setDemoMode(enable);
    await loadProfile();
    showToast(enable ? "Switched to Sample Farmer Household (Demo)" : "Switched back to your household profile");
  };

  const t = useCallback((key) => translate(languageCode, key), [languageCode]);

  const navigateToLesson = (slug) => {
    setSelectedLessonSlug(slug);
    setActiveTab("learn");
  };

  return (
    <AppContext.Provider
      value={{
        profile,
        setProfile,
        loadProfile,
        loading,
        activeTab,
        setActiveTab,
        languageCode,
        textSize,
        highContrast,
        explanationMode,
        audioEnabled,
        updatePreferences,
        isOffline,
        demoMode,
        toggleDemoMode,
        t,
        toast,
        showToast,
        selectedLessonSlug,
        setSelectedLessonSlug,
        navigateToLesson,
      }}
    >
      <div className={`min-h-screen text-scale-${textSize} ${highContrast ? "high-contrast" : ""}`}>
        {children}
      </div>
    </AppContext.Provider>
  );
}

export function useApp() {
  return useContext(AppContext);
}
