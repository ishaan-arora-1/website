import {useEffect} from 'react';
import {useLocation} from 'react-router';

const TARGETS =
  '.section__head,.collection__head,.tile,.split__media,.split__body,.feature__media,.feature__body,.promises,.steps,.band__in,.verse > *,.grid > .pcard,.callout,.contact__card';

/**
 * Fades content in as it scrolls into view. Only things below the fold are
 * hidden, so the first screen never flashes, and nothing is hidden at all
 * unless this script runs or when the visitor prefers reduced motion.
 */
export function Reveal() {
  const {pathname} = useLocation();
  useEffect(() => {
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (!('IntersectionObserver' in window)) return;
    document.documentElement.classList.add('js-reveal');
    const io = new IntersectionObserver(
      (entries) => {
        for (const e of entries) {
          if (e.isIntersecting) {
            e.target.classList.add('in');
            io.unobserve(e.target);
          }
        }
      },
      {rootMargin: '0px 0px -8% 0px', threshold: 0.08},
    );
    const els = Array.from(document.querySelectorAll<HTMLElement>(TARGETS));
    els.forEach((el, i) => {
      if (el.getBoundingClientRect().top < window.innerHeight * 0.95) return;
      const sibs = el.parentElement ? Array.from(el.parentElement.children) : [];
      el.style.transitionDelay = `${Math.min(sibs.indexOf(el), 6) * 70}ms`;
      el.classList.add('rv');
      io.observe(el);
    });
    return () => io.disconnect();
  }, [pathname]);
  return null;
}
