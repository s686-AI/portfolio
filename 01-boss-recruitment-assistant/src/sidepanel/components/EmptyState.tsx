import React from "react";

interface EmptyStateProps {
  icon: string;
  title: string;
  description: string;
}

export const EmptyState: React.FC<EmptyStateProps> = ({ icon, title, description }) => (
  <div className="flex flex-col items-center justify-center py-16 px-4 text-center">
    <span className="text-4xl mb-3">{icon}</span>
    <div className="text-sm font-medium mb-1">{title}</div>
    <div className="text-xs text-gray-500">{description}</div>
  </div>
);