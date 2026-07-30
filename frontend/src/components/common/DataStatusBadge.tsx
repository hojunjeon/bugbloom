'use client';

import React from 'react';
import { DataStatus } from '@/types';

interface DataStatusBadgeProps {
  status: DataStatus;
  size?: 'xs' | 'sm' | 'md';
}

const statusConfig: Record<DataStatus, { label: string; color: string; bgColor: string }> = {
  realtime: {
    label: '실시간',
    color: 'text-terminal-green',
    bgColor: 'bg-terminal-green/10 border-terminal-green/30',
  },
  delayed: {
    label: '지연',
    color: 'text-terminal-yellow',
    bgColor: 'bg-terminal-yellow/10 border-terminal-yellow/30',
  },
  unavailable: {
    label: '데이터 없음',
    color: 'text-terminal-red',
    bgColor: 'bg-terminal-red/10 border-terminal-red/30',
  },
  api_key_required: {
    label: 'API 키 필요',
    color: 'text-terminal-orange',
    bgColor: 'bg-terminal-orange/10 border-terminal-orange/30',
  },
};

const sizeClasses = {
  xs: 'px-1 py-0 text-[9px]',
  sm: 'px-1.5 py-0.5 text-xxs',
  md: 'px-2 py-1 text-xs',
};

export default function DataStatusBadge({ status, size = 'sm' }: DataStatusBadgeProps) {
  const config = statusConfig[status];

  return (
    <span
      className={`inline-flex items-center gap-1 rounded-sm border font-medium ${config.color} ${config.bgColor} ${sizeClasses[size]}`}
    >
      <span
        className={`w-1.5 h-1.5 rounded-full ${
          status === 'realtime'
            ? 'bg-terminal-green animate-pulse'
            : status === 'delayed'
            ? 'bg-terminal-yellow'
            : status === 'api_key_required'
            ? 'bg-terminal-orange'
            : 'bg-terminal-red'
        }`}
      />
      {config.label}
    </span>
  );
}
