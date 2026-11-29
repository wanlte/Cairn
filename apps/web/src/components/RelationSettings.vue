<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { Check, Clock3, HeartHandshake, LoaderCircle, Plus, ShieldCheck, Trash2 } from 'lucide-vue-next'
import { platformApi } from '../api/platformApi'
import { auth } from '../stores/auth'
import { friendlyError } from '../utils/friendly'
import type { ConsentRecord, PairRelationship } from '../types'

const pairs = ref<PairRelationship[]>([])
const consents = ref<ConsentRecord[]>([])
const email = ref('')
const note = ref('')
const busy = ref('')
const error = ref('')
const message = ref('')

const myId = computed(() => auth.state.profile.id)

function otherId(pair: PairRelationship): number {
  return pair.user_a_id === myId.value ? pair.user_b_id : pair.user_a_id
}

function activeGrant(pair: PairRelationship): ConsentRecord | undefined {
  return consents.value.find(
    (item) => item.counterpart_id === otherId(pair) && item.granted && !item.revoked_at,
  )
}

async function load(): Promise<void> {
  try {
    const [list, grants] = await Promise.all([
      platformApi.listPairs(),
      platformApi.listConsents('pair_analysis'),
    ])
    pairs.value = list.filter((item) => !item.revoked_at)
    consents.value = grants
  } catch (err) {
    error.value = friendlyError(err)
  }
}

async function create(): Promise<void> {
  if (!email.value.trim()) return
  busy.value = 'create'
  error.value = ''
  message.value = ''
  try {
    await platformApi.createPair({
      counterpart_email: email.value.trim(),
      ...(note.value.trim() ? { note: note.value.trim() } : {}),
    })
    email.value = ''
    note.value = ''
    message.value = '关系已发出，等对方确认后就能授权了'
    await load()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = ''
  }
}

async function confirm(pair: PairRelationship): Promise<void> {
  busy.value = `confirm-${pair.id}`
  error.value = ''
  message.value = ''
  try {
    await platformApi.confirmPair(pair.id)
    message.value = '这段关系已经生效'
    await load()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = ''
  }
}

async function revokePair(pair: PairRelationship): Promise<void> {
  busy.value = `pair-${pair.id}`
  error.value = ''
  message.value = ''
  try {
    await platformApi.revokePair(pair.id)
    message.value = '关系已撤销'
    await load()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = ''
  }
}

async function grant(pair: PairRelationship): Promise<void> {
  busy.value = `grant-${pair.id}`
  error.value = ''
  message.value = ''
  try {
    await platformApi.grantConsent({
      consent_type: 'pair_analysis',
      counterpart_id: otherId(pair),
    })
    message.value = '已允许对方一起做双人分析，对方也需要授权'
    await load()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = ''
  }
}

async function revokeGrant(pair: PairRelationship): Promise<void> {
  const grant = activeGrant(pair)
  if (!grant) return
  busy.value = `consent-${pair.id}`
  error.value = ''
  message.value = ''
  try {
    await platformApi.revokeConsent(grant.id)
    message.value = '已撤销这次授权'
    await load()
  } catch (err) {
    error.value = friendlyError(err)
  } finally {
    busy.value = ''
  }
}

onMounted(load)
defineExpose({ load })
</script>

<template>
  <section class="mt-4 rounded-[18px] border border-[#eef0f6] p-4">
    <div class="flex items-center gap-2">
      <HeartHandshake :size="15" class="text-brand" />
      <h3 class="text-[14px] font-semibold text-ink">授权关系</h3>
    </div>
    <p class="mt-1 text-[11px] leading-relaxed text-muted">
      用对方的注册邮箱建立关系，双方确认并都允许后才能做双人分析。不会显示内部编号。
    </p>

    <p v-if="message" class="mt-3 flex items-center gap-1.5 rounded-xl bg-[#e7f6f3] px-3 py-2 text-[11px] text-teal">
      <Check :size="12" /> {{ message }}
    </p>
    <p v-if="error" class="mt-3 rounded-xl bg-red-50 px-3 py-2 text-[11px] text-[#b42318]">{{ error }}</p>

    <div class="mt-3 flex flex-col gap-2 sm:flex-row">
      <input v-model="email" class="field flex-1 text-[12px]" type="email" placeholder="对方的注册邮箱" />
      <input v-model="note" class="field flex-1 text-[12px]" placeholder="备注（可选，比如同事）" maxlength="60" />
      <button type="button" class="btn small" :disabled="busy === 'create' || !email.trim()" @click="create">
        <LoaderCircle v-if="busy === 'create'" :size="13" class="animate-spin" />
        <Plus v-else :size="13" class="mr-1 inline" /> 建立关系
      </button>
    </div>

    <div v-if="pairs.length" class="mt-4 space-y-2">
      <div v-for="pair in pairs" :key="pair.id" class="rounded-[12px] border border-[#eef0f6] bg-[#fcfcfd] px-3.5 py-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="flex items-center gap-2">
            <span class="text-[13px] font-medium text-ink">对方</span>
            <span v-if="pair.status === 'ACTIVE'" class="badge green"><Check :size="11" class="mr-1" />已生效</span>
            <span v-else class="badge amber"><Clock3 :size="11" class="mr-1" />等待对方确认</span>
          </div>
          <button
            type="button"
            class="flex h-7 w-7 items-center justify-center rounded-lg text-[#9aa2b4] hover:bg-red-50 hover:text-[#b42318]"
            :disabled="busy === `pair-${pair.id}`"
            aria-label="撤销关系"
            @click="revokePair(pair)"
          >
            <Trash2 :size="13" />
          </button>
        </div>
        <p v-if="pair.note" class="mt-1 text-[11px] text-muted">备注：{{ pair.note }}</p>

        <div class="mt-2.5 flex flex-wrap items-center gap-2 border-t border-[#eef0f6] pt-2.5">
          <span class="badge" :class="activeGrant(pair) ? 'green' : 'gray'">
            <ShieldCheck :size="11" class="mr-1" />{{ activeGrant(pair) ? '你已允许双人分析' : '你还没授权' }}
          </span>
          <button
            v-if="pair.status === 'ACTIVE' && pair.created_by !== myId"
            type="button"
            class="btn ghost small"
            :disabled="busy === `confirm-${pair.id}`"
            @click="confirm(pair)"
          >
            确认这段关系
          </button>
          <button
            v-if="pair.status === 'ACTIVE' && !activeGrant(pair)"
            type="button"
            class="btn ghost small"
            :disabled="busy === `grant-${pair.id}`"
            @click="grant(pair)"
          >
            允许双人分析
          </button>
          <button
            v-if="activeGrant(pair)"
            type="button"
            class="btn ghost small"
            :disabled="busy === `consent-${pair.id}`"
            @click="revokeGrant(pair)"
          >
            撤销授权
          </button>
        </div>
        <p v-if="pair.status === 'ACTIVE' && !activeGrant(pair)" class="mt-2 text-[10px] text-[#a2958a]">
          还需要对方也授权，实验室里才能选这段关系。
        </p>
      </div>
    </div>
    <p v-else class="mt-4 rounded-[12px] border border-dashed border-[#e4e8f0] px-3 py-5 text-center text-[11px] text-[#a3abbb]">
      还没有授权关系。先添加一位对方的邮箱吧。
    </p>
  </section>
</template>
