'use client';

import React, { useState } from 'react';
import TopMenuBar from '@/components/layout/TopMenuBar';
import IndexStrip from '@/components/layout/IndexStrip';
import TabBar from '@/components/layout/TabBar';
import PanelContainer from '@/components/layout/PanelContainer';
import Sidebar from '@/components/layout/Sidebar';
import LoginModal from '@/components/auth/LoginModal';
import SettingsModal from '@/components/auth/SettingsModal';
import ErrorBoundary from '@/components/common/ErrorBoundary';

export default function TerminalPage() {
  const [showLoginModal, setShowLoginModal] = useState(false);

  return (
    <ErrorBoundary>
      <div className="h-screen flex flex-col overflow-hidden bg-terminal-bg">
        {/* Top Menu Bar */}
        <TopMenuBar />

        {/* Index Strip */}
        <IndexStrip />

        {/* Tab Bar */}
        <TabBar />

        {/* Main Content Area */}
        <div className="flex-1 flex overflow-hidden">
          {/* Sidebar */}
          <Sidebar />

          {/* Panel Container */}
          <PanelContainer />
        </div>

        {/* Modals */}
        <LoginModal isOpen={showLoginModal} onClose={() => setShowLoginModal(false)} />
        <SettingsModal />
      </div>
    </ErrorBoundary>
  );
}
