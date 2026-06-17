import { onMounted, onUnmounted } from "vue"
import gsap from "gsap"
import { ScrollTrigger } from "gsap/ScrollTrigger"

gsap.registerPlugin(ScrollTrigger)

/**
 * 通用交错入场动画
 */
export function useStaggerAnimation(containerRef, selector, options = {}) {
  const { y = 50, opacity = 0, stagger = 0.1, duration = 0.6, start = "top 80%" } = options

  onMounted(() => {
    if (!containerRef.value) return
    const elements = containerRef.value.querySelectorAll(selector)
    if (elements.length === 0) return

    gsap.from(elements, {
      scrollTrigger: {
        trigger: containerRef.value,
        start,
        once: true,
      },
      y,
      opacity,
      stagger,
      duration,
      ease: "power2.out",
    })
  })

  onUnmounted(() => {
    ScrollTrigger.getAll().forEach((t) => t.kill())
  })
}

/**
 * 按钮点击缩放回弹动画
 */
export function useButtonAnimation() {
  function animateClick(el) {
    if (!el) return
    gsap.to(el, {
      scale: 0.95,
      duration: 0.1,
      yoyo: true,
      repeat: 1,
      ease: "power2.inOut",
    })
  }
  return { animateClick }
}

/**
 * 数字递增动画
 */
export function useCountUp(targetRef, endValue, options = {}) {
  const { duration = 2, ease = "power1.out" } = options

  onMounted(() => {
    if (!targetRef.value) return

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            const obj = { val: 0 }
            gsap.to(obj, {
              val: endValue,
              duration,
              ease,
              onUpdate: () => {
                targetRef.value.textContent = Math.floor(obj.val).toLocaleString()
              },
            })
            observer.unobserve(entry.target)
          }
        })
      },
      { threshold: 0.5 }
    )

    observer.observe(targetRef.value)

    onUnmounted(() => {
      observer.disconnect()
    })
  })
}

/**
 * 图片加载淡入效果
 */
export function useImageReveal(imgRef) {
  onMounted(() => {
    if (!imgRef.value) return
    gsap.from(imgRef.value, {
      opacity: 0,
      filter: "blur(10px)",
      duration: 0.8,
      ease: "power2.out",
    })
  })
}

/**
 * 响应式动画
 */
export function useResponsiveAnimation() {
  const mm = gsap.matchMedia()

  function addAnimation(mediaQuery, animationFn) {
    mm.add(mediaQuery, animationFn)
  }

  onUnmounted(() => {
    mm.revert()
  })

  return { addAnimation }
}
