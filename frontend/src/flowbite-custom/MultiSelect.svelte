<script lang="ts">
  import { onMount, onDestroy, createEventDispatcher } from 'svelte';
  import type { FormSizeType, SelectOptionType } from '../../node_modules/flowbite-svelte/dist/types';
  import Badge from '../../node_modules/flowbite-svelte/dist/badge/Badge.svelte';
  import CloseButton from '../../node_modules/flowbite-svelte/dist/utils/CloseButton.svelte';
  import { twMerge } from 'tailwind-merge';

  export let items: SelectOptionType<any>[] = [];
  export let value: (string | number)[] = [];
  export let size: FormSizeType = 'md';
  export let dropdownClass: string = '';
  export let placeholder: string = '';
  export let disabled: boolean = false;

  const dispatcher = createEventDispatcher();

  let show: boolean = false;
  let triggerEl: HTMLElement | undefined;
  let ddTop: number = 0;
  let ddLeft: number = 0;
  let ddWidth: number = 0;

  $: ddStyle = `position: fixed; top: ${ddTop}px; left: ${ddLeft}px; width: ${ddWidth}px;`;

  const sizes = {
    sm: 'px-2 py-1 min-h-[2.4rem]',
    md: 'px-3 py-1 min-h-[2.7rem]',
    lg: 'px-4 py-2 min-h-[3.2rem]'
  };

  const multiSelectClass = 'relative border border-gray-300 flex items-center rounded-lg gap-2 dark:border-gray-600 ring-primary-500 dark:ring-primary-500 focus-visible:outline-none';

  let multiSelectDropdown: string;
  $: multiSelectDropdown = twMerge('z-50 p-3 flex flex-col gap-1 max-h-64 bg-white border border-gray-300 dark:bg-gray-700 dark:border-gray-600 rounded-lg cursor-pointer overflow-y-scroll', dropdownClass);

  const itemsClass = 'py-2 px-3 rounded-lg text-gray-600 hover:text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:text-gray-300 dark:hover:bg-gray-600';
  const itemsSelectClass = 'bg-gray-100 text-black font-semibold hover:text-black dark:text-white dark:bg-gray-600 dark:hover:text-white';
  const activeItemClass = 'bg-primary-100 text-primary-500 dark:bg-primary-500 dark:text-primary-100 hover:bg-primary-100 dark:hover:bg-primary-500 hover:text-primary-600 dark:hover:text-primary-100';

  let activeIndex: number | null = null;
  $: activeItem = activeIndex !== null ? items[(activeIndex % items.length + items.length) % items.length] : null;

  function positionDropdown() {
    if (!triggerEl) return;
    const rect = triggerEl.getBoundingClientRect();
    ddTop = rect.bottom + 4;
    ddLeft = rect.left;
    ddWidth = rect.width;
  }

  function reposition() {
    if (show) positionDropdown();
  }

  onMount(() => {
    window.addEventListener('scroll', reposition, true);
    window.addEventListener('resize', reposition);
  });

  onDestroy(() => {
    window.removeEventListener('scroll', reposition, true);
    window.removeEventListener('resize', reposition);
  });

  function toggle() {
    if (disabled) return;
    show = !show;
    if (show) positionDropdown();
  }

  const selectOption = (select: SelectOptionType<any>) => {
    if (disabled) return;
    if (select.disabled) return;
    if (value.includes(select.value)) {
      clearThisOption(select);
    } else {
      value = [...value, select.value];
      dispatcher('change');
    }
  };

  const clearAll = (e: MouseEvent) => {
    if (disabled) return;
    e.stopPropagation();
    value = [];
    dispatcher('change');
  };

  const clearThisOption = (select: SelectOptionType<any>) => {
    if (disabled) return;
    if (value.includes(select.value)) {
      value = value.filter((o) => o !== select.value);
      dispatcher('change');
    }
  };

  function handleEscape() {
    if (disabled) return;
    if (show) show = false;
  }

  function handleToggleActiveItem() {
    if (disabled) return;
    if (!show) {
      show = true;
      positionDropdown();
      activeIndex = 0;
    } else if (activeItem !== null) {
      selectOption(activeItem);
    }
  }

  function handleArrowUpDown(offset: number) {
    if (disabled) return;
    if (!show) {
      show = true;
      positionDropdown();
      activeIndex = 0;
    } else if (activeIndex !== null) {
      activeIndex += offset;
    } else {
      activeIndex = 0;
    }
  }

  function handleKeyDown(event: KeyboardEvent) {
    if (disabled) return;
    switch (event.key) {
      case 'Escape':
        handleEscape();
        break;
      case 'Enter':
      case ' ':
        handleToggleActiveItem();
        break;
      case 'ArrowDown':
        handleArrowUpDown(1);
        break;
      case 'ArrowUp':
        handleArrowUpDown(-1);
        break;
      default:
        return;
    }
    event.stopPropagation();
    event.preventDefault();
  }
</script>

<!-- Hidden select for form submission -->
<select {...$$restProps} {value} hidden multiple on:input>
  {#each items as item (item.value)}
    <option value={item.value} disabled={item.disabled}>{item.name}</option>
  {/each}
</select>
<div on:click={toggle} on:focusout={() => !disabled && (show = false)} on:keydown={handleKeyDown} tabindex="0" role="listbox" bind:this={triggerEl} class={twMerge(multiSelectClass, sizes[size], $$props.class, !disabled && 'focus-within:ring-1 focus-within:border-primary-500 dark:focus-within:border-primary-500', disabled && 'opacity-50 cursor-not-allowed')}>
  {#if !value.length}
    <span class="text-gray-400">{placeholder}</span>
  {/if}
  <span class="flex gap-2 flex-wrap">
    {#if value.length}
      {#each items.filter((item) => value.includes(item.value)) as item (item.name)}
        <slot {item} clear={() => clearThisOption(item)}>
          <Badge color="dark" large={size === 'lg'} dismissable params={{ duration: 100 }} on:close={() => clearThisOption(item)} class={disabled ? 'pointer-events-none' : undefined}>
            {item.name}
          </Badge>
        </slot>
      {/each}
    {/if}
  </span>
  <div class="flex ms-auto gap-2 items-center">
    {#if value.length}
      <CloseButton {size} on:click={clearAll} color="none" class={twMerge('p-0 focus:ring-gray-400 dark:text-white', disabled && 'cursor-not-allowed')} disabled={disabled} />
    {/if}
    <div class="w-[1px] bg-gray-300 dark:bg-gray-600"></div>
    <svg class={twMerge('cursor-pointer h-3 w-3 ms-1 text-gray-800 dark:text-white', disabled && 'cursor-not-allowed')} aria-hidden="true" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 10 6">
      <path stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d={show ? 'm1 5 4-4 4 4' : 'm9 1-4 4-4-4'} />
    </svg>
  </div>

  {#if show}
    <div on:click|stopPropagation role="presentation" style={ddStyle} class={multiSelectDropdown}>
      {#each items as item (item.name)}
        <div on:click={() => selectOption(item)} role="presentation" class={twMerge(itemsClass, value.includes(item.value) && itemsSelectClass, activeItem === item && activeItemClass, disabled && 'pointer-events-none', item.disabled && 'opacity-50 cursor-not-allowed')}>
          {item.name}
        </div>
      {/each}
    </div>
  {/if}
</div>
