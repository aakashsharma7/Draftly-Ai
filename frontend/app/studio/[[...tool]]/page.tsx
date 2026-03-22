"use client";
import { NextStudio } from 'next-sanity/studio'
import config from '../../../sanity.config'

export default function StudioPage() {
  return (
    <div className="absolute inset-0 z-[100] bg-white h-screen">
       <NextStudio config={config} />
    </div>
  );
}
