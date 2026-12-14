<script lang="ts">
    import { onMount } from 'svelte';

    import { Tabs, TabItem } from 'flowbite-svelte';
    import {
      AdjustmentsHorizontalSolid, RocketSolid, DatabaseSolid, BookSolid, DrawSquareSolid, LockSolid, InboxFullSolid,
    } from 'flowbite-svelte-icons'

    import { share } from './Share.js';
    import { tq } from '../util/translate.js';
    import { getStoredRedirectHash } from '../util/main.js';
    import { baseUrl } from '../util/base.js';
    import { classTabButton, classTabTitle, classTab, classTabDiv, classTabButtonDiv } from './Style.js';

    import Settings from './system/Settings.svelte';
    import APIKeys from './system/APIKeys.svelte';
    import Environment from './system/Environment.svelte';
    import Permissions from './system/Permissions.svelte';
    import SSHHostkeys from './system/SSHHostkeys.svelte';

    const classIFrameDiv = 'w-full h-full';
    const classIFrame = 'w-full h-full overflow-y-auto overflow-x-hidden border-none';

    let loaded = $state(false);
    let openTab = $state({
      settings: false,
      api_keys: false,
      api_docs: false,
      admin: false,
      environment: false,
      permission: false,
      ssh_hostkey: false,
    });
  
    function updateURLHash(_: any) {
      // save open tab to URL
      if (!loaded) {
        return;
      }

      let fragment = 'settings';
      if (openTab.api_keys) {
        fragment = 'api_keys';
      } else if (openTab.admin) {
        fragment = 'admin';
      } else if (openTab.api_docs) {
        fragment = 'api_docs';
      } else if (openTab.environment) {
        fragment = 'env';
      } else if (openTab.permission) {
        fragment = 'permission';
      } else if (openTab.ssh_hostkey) {
        fragment = 'hostkey';
      }

      window.location.hash = fragment;
    }

    $effect(() => {
      updateURLHash(openTab);
    });

    function t(code: string) : string {
      return tq($share, code);
    }

    onMount(() => {
      // restore a route requested before a login-redirect
      const storedHash = getStoredRedirectHash();
      if (storedHash) {
        window.location.hash = storedHash;
      }

      // restore open tab from URL
      let f = window.location.hash;
      if (f.includes('?')) {
        f = f.split('?')[0];
      }

      if (f == '#api_keys') {
        openTab.api_keys = true;
      } else if (f == '#admin') {
        openTab.admin = true;
      } else if (f == '#api_docs') {
        openTab.api_docs = true;
      } else if (f == '#env') {
        openTab.environment = true;
      } else if (f == '#permission') {
        openTab.permission = true;
      } else if (f == '#hostkey') {
        openTab.ssh_hostkey = true;
      } else {
        openTab.settings = true;
      }
      setTimeout(() => {loaded = true}, 500);
    })
</script>

<div class={classTab}>
  <Tabs tabStyle="underline" contentClass={classTabDiv} defaultClass={classTabButtonDiv}>
    <TabItem bind:open={openTab.settings} divClass="h-full" defaultClass="{classTabButton} tab-settings">
      <div slot="title" class={classTabTitle}>
        <AdjustmentsHorizontalSolid size="md" /> {t('system.settings')}
      </div>
      <Settings bind:open={openTab.settings}/>
    </TabItem>

    <TabItem bind:open={openTab.permission} defaultClass="{classTabButton} tab-perm">
      <div slot="title" class={classTabTitle}>
        <LockSolid size="md" /> {t('system.permission')}
      </div>
      <Permissions bind:open={openTab.permission}/>
    </TabItem>

    <TabItem bind:open={openTab.admin} divClass={classIFrameDiv} defaultClass="{classTabButton} tab-admin">
      <div slot="title" class={classTabTitle}>
        <DatabaseSolid size="md" /> {t('system.admin')}
      </div>
      <iframe src="/_admin/" title="Admin" class={classIFrame}
        frameborder=0 marginheight=0 marginwidth=0></iframe>
      <div id="loaded" class="h-0 w-0"></div>
    </TabItem>

    <TabItem bind:open={openTab.environment} divClass="h-full" defaultClass="{classTabButton} tab-env">
      <div slot="title" class={classTabTitle}>
        <DrawSquareSolid size="md" /> {t('system.environment')}
      </div>
      <Environment bind:open={openTab.environment}/>
    </TabItem>

    <TabItem bind:open={openTab.api_keys} defaultClass="{classTabButton} tab-api-keys">
      <div slot="title" class={classTabTitle}>
        <RocketSolid size="md" /> {t('system.api_keys')}
      </div>
      <APIKeys bind:open={openTab.api_keys}/>
    </TabItem>

    <TabItem bind:open={openTab.api_docs} divClass={classIFrameDiv} defaultClass="{classTabButton} tab-api-docs">
      <div slot="title" class={classTabTitle}>
        <BookSolid size="md" /> {t('system.api_docs')}
      </div>
      <iframe src={baseUrl('/api/_docs')} title="API Docs" class={classIFrame}
        frameborder=0 marginheight=0 marginwidth=0></iframe>
      <div id="loaded" class="h-0 w-0"></div>
    </TabItem>

    <TabItem bind:open={openTab.ssh_hostkey} defaultClass="{classTabButton} tab-ssh-hostkey">
      <div slot="title" class={classTabTitle}>
        <InboxFullSolid size="md" /> {t('system.ssh_hostkey')}
      </div>
      <SSHHostkeys bind:open={openTab.ssh_hostkey}/>
    </TabItem>
  </Tabs>
</div>
