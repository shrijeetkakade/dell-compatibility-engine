'use client';

import React, { ButtonHTMLAttributes } from 'react';

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  children: React.ReactNode;
  variant?: 'default' | 'destructive';
}

export function Button({
  children,
  variant = 'default',
  className = '',
  ...props
}: ButtonProps) {
  const variantClass =
    variant === 'destructive'
      ? 'bg-red-600 hover:bg-red-700'
      : 'bg-blue-600 hover:bg-blue-700';

  return (
    <button
      {...props}
      className={`px-4 py-2 rounded-lg text-white transition ${variantClass} ${className}`}
    >
      {children}
    </button>
  );
}