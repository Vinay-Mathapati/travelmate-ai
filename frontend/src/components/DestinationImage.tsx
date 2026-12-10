import React, { useState } from 'react';
import { MapPin } from 'lucide-react';

interface Props {
  src: string;
  alt: string;
  className?: string;
}

export function DestinationImage({ src, alt, className = '' }: Props) {
  const [failed, setFailed] = useState(false);

  if (failed || !src) {
    return (
      <div
        className={`flex flex-col items-center justify-center bg-gradient-to-br from-teal-700 via-sky-700 to-navy-900 text-white ${className}`}
      >
        <MapPin className="h-8 w-8 opacity-80 mb-1" />
        <span className="text-xs font-semibold tracking-wide opacity-90">{alt}</span>
      </div>
    );
  }

  return (
    <img
      src={src}
      alt={alt}
      loading="lazy"
      onError={() => setFailed(true)}
      className={className}
    />
  );
}
