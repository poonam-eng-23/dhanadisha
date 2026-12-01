import React from "react";
import Layout from "./components/Layout";
import { AppProvider, useApp } from "./context/AppContext";
import BankingSchemes from "./modules/BankingSchemes";
import FraudShield from "./modules/FraudShield";
import FutureShock from "./modules/FutureShock";
import LearnFinance from "./modules/LearnFinance";
import LoanLens from "./modules/LoanLens";
import MyProgress from "./modules/MyProgress";
import SavingsPlanner from "./modules/SavingsPlanner";
import SmartBudget from "./modules/SmartBudget";
import VoiceSaathi from "./modules/VoiceSaathi";
import FinancialProfile from "./pages/FinancialProfile";
import HomeDashboard from "./pages/HomeDashboard";
import Onboarding from "./pages/Onboarding";
import SettingsPage from "./pages/SettingsPage";

function MainRouter() {
  const { profile, loading, activeTab, setActiveTab } = useApp();

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#FFF9EF] text-[#145A43] font-extrabold text-lg">
        Loading DHANADISHA...
      </div>
    );
  }

  if (profile && !profile.onboarding_completed && !profile.is_demo) {
    return <Onboarding onComplete={() => setActiveTab("home")} />;
  }

  const renderModule = () => {
    switch (activeTab) {
      case "home":
        return <HomeDashboard />;
      case "profile":
        return <FinancialProfile />;
      case "learn":
        return <LearnFinance />;
      case "budget":
        return <SmartBudget />;
      case "savings":
        return <SavingsPlanner />;
      case "schemes":
        return <BankingSchemes />;
      case "loanlens":
        return <LoanLens />;
      case "futureshock":
        return <FutureShock />;
      case "fraudshield":
        return <FraudShield />;
      case "saathi":
        return <VoiceSaathi />;
      case "progress":
        return <MyProgress />;
      case "settings":
        return <SettingsPage />;
      default:
        return <HomeDashboard />;
    }
  };

  return <Layout>{renderModule()}</Layout>;
}

export default function App() {
  return (
    <AppProvider>
      <MainRouter />
    </AppProvider>
  );
}
