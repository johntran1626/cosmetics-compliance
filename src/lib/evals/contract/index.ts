import type { MarketContract } from "./types";
import { contract as asean } from "./markets/asean";
import { contract as china } from "./markets/china";
import { contract as eu } from "./markets/eu";
import { contract as india } from "./markets/india";
import { contract as japan } from "./markets/japan";
import { contract as korea } from "./markets/korea";
import { contract as taiwan } from "./markets/taiwan";
import { contract as turkey } from "./markets/turkey";
import { contract as us } from "./markets/us";
import { contract as vietnam } from "./markets/vietnam";
import { contract as thailand } from "./markets/thailand";
import { contract as philippines } from "./markets/philippines";
import { contract as saudi } from "./markets/saudi";
import { contract as uae } from "./markets/uae";

/** Every market's rule files. A new market adds its file here (one line) and nothing else. */
export const CONTRACTS: MarketContract[] = [asean, china, eu, india, japan, korea, taiwan, turkey, us, vietnam, thailand, philippines, saudi, uae];

/** Hand-written sample cards from the first build (no saved source); kept, but not parsed data. */
export const SEED_CARD_IDS = ["fda-cures-eczema-claim", "global-glycerin-allowed"];
