"use client";

import React from "react";
import Link from "next/link";
import { ChevronRight } from "lucide-react";

interface BreadcrumbItem {
  label: string;
  href?: string;
}

interface PageHeaderProps {
  title: string;
  description?: string;
  badge?: string;
  breadcrumbs?: BreadcrumbItem[];
  actions?: React.ReactNode;
}

export const PageHeader: React.FC<PageHeaderProps> = ({
  title,
  description,
  badge,
  breadcrumbs = [{ label: "SentinelX", href: "/" }, { label: "Enterprise Management", href: "/management" }],
  actions,
}) => {
  return (
    <div className="mb-6 pb-5 border-b border-mc-border flex flex-col md:flex-row md:items-center md:justify-between gap-4">
      <div>
        {/* Breadcrumb path */}
        <nav className="flex items-center space-x-1.5 text-[11px] font-mono text-mc-muted mb-2">
          {breadcrumbs.map((item, idx) => (
            <React.Fragment key={idx}>
              {idx > 0 && <ChevronRight className="w-3 h-3 text-mc-border-light" />}
              {item.href ? (
                <Link
                  href={item.href}
                  className="hover:text-mc-text transition-colors duration-150"
                >
                  {item.label}
                </Link>
              ) : (
                <span className="text-mc-accent">{item.label}</span>
              )}
            </React.Fragment>
          ))}
        </nav>

        {/* Title and Badge */}
        <div className="flex items-center space-x-3">
          <h1 className="text-2xl font-bold font-display tracking-wide text-mc-text">
            {title}
          </h1>
          {badge && (
            <span className="text-xs font-mono px-2 py-0.5 rounded-sm bg-mc-panel border border-mc-accent/40 text-mc-accent tracking-wider uppercase">
              {badge}
            </span>
          )}
        </div>

        {/* Subtitle / Description */}
        {description && (
          <p className="mt-1 text-sm text-mc-muted font-sans max-w-3xl">
            {description}
          </p>
        )}
      </div>

      {/* Action Buttons */}
      {actions && (
        <div className="flex items-center space-x-2.5 flex-shrink-0">
          {actions}
        </div>
      )}
    </div>
  );
};
