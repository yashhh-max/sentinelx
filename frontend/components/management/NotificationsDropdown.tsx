"use client";

import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { Bell, CheckCheck, ExternalLink, AlertTriangle, ShieldAlert, Info } from "lucide-react";
import { fetchNotifications, markNotificationRead, markAllNotificationsRead } from "@/lib/api";

interface NotificationItem {
  id: string;
  event_type: string;
  title: string;
  message: string;
  severity: string;
  link?: string;
  is_read: boolean;
  created_at?: string;
}

export const NotificationsDropdown: React.FC = () => {
  const [notifications, setNotifications] = useState<NotificationItem[]>([]);
  const [unreadCount, setUnreadCount] = useState<number>(0);
  const [isOpen, setIsOpen] = useState<boolean>(false);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const loadNotifications = async () => {
    try {
      const data = await fetchNotifications();
      if (Array.isArray(data)) {
        setNotifications(data);
        setUnreadCount(data.filter((n) => !n.is_read).length);
      }
    } catch (e) {
      // Quiet fail if backend restarting
    }
  };

  useEffect(() => {
    loadNotifications();
    const interval = setInterval(loadNotifications, 15000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleMarkAllRead = async () => {
    try {
      await markAllNotificationsRead();
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })));
      setUnreadCount(0);
    } catch (e) {
      console.error(e);
    }
  };

  const handleItemClick = async (item: NotificationItem) => {
    if (!item.is_read) {
      try {
        await markNotificationRead(item.id);
        setNotifications((prev) =>
          prev.map((n) => (n.id === item.id ? { ...n, is_read: true } : n))
        );
        setUnreadCount((prev) => Math.max(0, prev - 1));
      } catch (e) {
        console.error(e);
      }
    }
    setIsOpen(false);
  };

  const getSeverityIcon = (sev: string) => {
    switch (sev.toUpperCase()) {
      case "CRITICAL":
        return <ShieldAlert className="w-4 h-4 text-red-400 flex-shrink-0" />;
      case "WARNING":
        return <AlertTriangle className="w-4 h-4 text-amber-400 flex-shrink-0" />;
      default:
        return <Info className="w-4 h-4 text-cyan-400 flex-shrink-0" />;
    }
  };

  return (
    <div className="relative inline-block text-left" ref={dropdownRef}>
      {/* Bell Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="relative p-2 rounded-sm bg-mc-panel hover:bg-mc-surface border border-mc-border hover:border-mc-border-light text-mc-text transition-all duration-150"
        title="Notifications"
      >
        <Bell className="w-4 h-4 text-mc-muted hover:text-mc-text transition-colors" />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 flex h-4 w-4 items-center justify-center rounded-full bg-red-500 text-[9px] font-mono font-bold text-white shadow-lg">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {/* Dropdown Box */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-84 sm:w-96 rounded-md bg-mc-panel border border-mc-border shadow-2xl z-50 py-2 backdrop-blur-md">
          {/* Header */}
          <div className="px-4 py-2 border-b border-mc-border flex items-center justify-between">
            <div className="flex items-center space-x-2">
              <span className="font-semibold text-xs text-mc-text">System Notifications</span>
              {unreadCount > 0 && (
                <span className="text-[10px] px-1.5 py-0.2 rounded bg-mc-accent/20 text-mc-accent font-mono">
                  {unreadCount} unread
                </span>
              )}
            </div>
            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllRead}
                className="flex items-center space-x-1 text-[11px] font-mono text-mc-muted hover:text-mc-accent transition-colors"
              >
                <CheckCheck className="w-3 h-3" />
                <span>Mark all read</span>
              </button>
            )}
          </div>

          {/* List */}
          <div className="max-h-80 overflow-y-auto divide-y divide-mc-border/40">
            {notifications.length === 0 ? (
              <div className="py-8 text-center text-xs font-mono text-mc-muted">
                No notifications received yet
              </div>
            ) : (
              notifications.map((n) => (
                <Link
                  key={n.id}
                  href={n.link || "#"}
                  onClick={() => handleItemClick(n)}
                  className={`block px-4 py-3 text-xs transition-colors ${
                    n.is_read
                      ? "bg-transparent hover:bg-mc-surface/40 text-mc-muted"
                      : "bg-mc-surface/60 hover:bg-mc-surface text-mc-text"
                  }`}
                >
                  <div className="flex items-start space-x-2.5">
                    <div className="mt-0.5">{getSeverityIcon(n.severity)}</div>
                    <div className="flex-1 min-w-0">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold font-mono text-mc-text truncate">
                          {n.title}
                        </span>
                        {!n.is_read && (
                          <span className="h-1.5 w-1.5 rounded-full bg-mc-accent flex-shrink-0" />
                        )}
                      </div>
                      <p className="mt-0.5 text-[11px] text-mc-muted line-clamp-2">
                        {n.message}
                      </p>
                      <div className="mt-1 flex items-center justify-between text-[9px] font-mono text-mc-muted/80">
                        <span>{n.event_type}</span>
                        {n.link && (
                          <span className="flex items-center space-x-0.5 text-mc-accent hover:underline">
                            <span>Open</span>
                            <ExternalLink className="w-2.5 h-2.5" />
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                </Link>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
};
